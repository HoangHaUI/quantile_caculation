from asyncio import Lock
from typing import Dict

import numpy as np
from sortedcontainers import SortedList

from app.schemas import Pool


class UpsertAction:
    INSERTED = "inserted"
    APPENDED = "appended"


class PoolPercentileService:
    MANUAL_CALCULATION_THRESHOLD = 100

    def __init__(self):
        self.lock = Lock()
        self.pools: Dict[int, Pool] = {}

    async def upsert_pool(self, pool: Pool):
        async with self.lock:
            if pool.id not in self.pools:
                return self._insert_pool(pool)

            return self._append_pool(pool)

    async def query_percentile(
        self, pool_id: int, percentile: float
    ) -> tuple[int, float]:
        pool = self.pools[pool_id]
        count = len(pool.values)
        percentile = self._calc_percentile(pool.values, percentile)
        return count, percentile

    def is_pool_exists(self, pool_id: int):
        return pool_id in self.pools

    def _insert_pool(self, pool: Pool):
        self.pools[pool.id] = pool

        return UpsertAction.INSERTED

    def _append_pool(self, pool: Pool):
        existing_pool = self.pools[pool.id]
        existing_pool.values.update(pool.values)
        return UpsertAction.APPENDED

    def _calc_percentile(self, values: SortedList[int], percentile: float) -> float:
        count = len(values)

        # if count < 100, calculate quantile without using library
        if count < self.MANUAL_CALCULATION_THRESHOLD:
            index = (percentile / 100) * (count - 1)
            lower = int(index)
            upper = lower + 1 if lower + 1 < count else lower
            fraction = index - lower

            quantile = values[lower] + fraction * (values[upper] - values[lower])
        else: # Using numpy if count >= 100
            quantile = np.percentile(values, percentile)

        return quantile
