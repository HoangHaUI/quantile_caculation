from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse

from app.dependencies import get_percentile_service
from app.schemas import (
    Pool,
    PoolCreate,
    PoolCreateResponse,
    PoolQuery,
    PoolQueryResponse,
)
from app.services import PoolPercentileService

app = FastAPI()


@app.exception_handler(Exception)
async def fallback_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"message": f"{exc.__class__.__name__}", "details": str(exc)},
    )


@app.post("/pools/create", response_model=PoolCreateResponse)
async def upsert_pool(
    pool: PoolCreate, cache: PoolPercentileService = Depends(get_percentile_service)
):
    pool = Pool(id=pool.id, values=pool.values)
    status = await cache.upsert_pool(pool)

    return {"status": status}


@app.post("/pools/", response_model=PoolQueryResponse)
async def read_pool(
    query: PoolQuery, cache: PoolPercentileService = Depends(get_percentile_service)
):
    if not cache.is_pool_exists(query.id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Pool not found"
        )
    if query.percentile > 100 or query.percentile < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Percentile must be in the range [0,100]"
        )
    count, quantile = await cache.query_percentile(query.id, query.percentile)

    return {"count": count, "quantile": quantile}
