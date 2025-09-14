from app.services import PoolPercentileService

pool_percentile_service = PoolPercentileService()


def get_percentile_service():
    return pool_percentile_service
