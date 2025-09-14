from typing import List, Literal

from pydantic import BaseModel, Field
from sortedcontainers import SortedList


class PoolCreate(BaseModel):
    id: int = Field(alias="poolId")
    values: List[int] = Field(alias="poolValues", min_length=1)


class PoolQuery(BaseModel):
    id: int = Field(alias="poolId")
    percentile: float


class Pool:
    def __init__(self, id: int, values: List[int]):
        self.id = id
        self.values = SortedList(values)

    id: int
    values: SortedList[int]


class PoolCreateResponse(BaseModel):
    status: Literal["inserted", "appended"]


class PoolQueryResponse(BaseModel):
    count: int
    quantile: float
