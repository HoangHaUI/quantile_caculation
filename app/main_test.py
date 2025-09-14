import pytest
from fastapi.testclient import TestClient

from app.main import app, get_percentile_service
from app.schemas import Pool
from app.services import PoolPercentileService


def empty_cache():
    return PoolPercentileService()


def cache_have_some_pools():
    service = PoolPercentileService()
    service._insert_pool(Pool(id=1, values=[0, 1]))

    return service


@pytest.fixture
def pool_data():
    return {"poolId": 1, "poolValues": [0, 1]}


def test_insert_pool(pool_data):
    app.dependency_overrides[get_percentile_service] = empty_cache
    client = TestClient(app)

    response = client.post("/pools/create", json=pool_data)

    assert response.status_code == 200
    assert response.json() == {"status": "inserted"}


def test_append_pool(pool_data):
    app.dependency_overrides[get_percentile_service] = cache_have_some_pools
    client = TestClient(app)

    response = client.post("/pools/create", json=pool_data)

    assert response.status_code == 200
    assert response.json() == {"status": "appended"}


@pytest.fixture
def large_pool_data():
    return {"poolId": 2, "poolValues": [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]}


@pytest.fixture
def cache_with_multiple_pools():
    pool1 = Pool(id=1, values=[0, 1, 2, 3, 4])
    pool2 = Pool(id=2, values=[10, 20, 30, 40, 50])
    return {pool1.id: pool1, pool2.id: pool2}


def test_percentile_calculation():
    values = [10, 20, 30, 40, 50]
    service = PoolPercentileService()

    assert service._calc_percentile(values, 0) == 10
    assert service._calc_percentile(values, 50) == 30
    assert service._calc_percentile(values, 100) == 50
    assert service._calc_percentile(values, 25) == 20
    assert service._calc_percentile(values, 75) == 40
    assert service._calc_percentile(values, 99) == 49.6


def test_read_nonexistent_pool():
    app.dependency_overrides[get_percentile_service] = empty_cache
    client = TestClient(app)
    response = client.post("/pools/", json={"poolId": 1, "percentile": 50})
    assert response.status_code == 404


def test_read_pool_valid_percentile():
    app.dependency_overrides[get_percentile_service] = cache_have_some_pools
    client = TestClient(app)
    response = client.post("/pools/", json={"poolId": 1, "percentile": 50})
    assert response.status_code == 200
    assert response.json() == {"count": 2, "quantile": 0.5}


def test_read_pool_different_percentiles():
    def cache_with_more_values():
        service = PoolPercentileService()
        service._insert_pool(Pool(id=1, values=[10, 20, 30, 40, 50]))
        return service

    app.dependency_overrides[get_percentile_service] = cache_with_more_values
    client = TestClient(app)

    # Test 0th percentile
    response = client.post("/pools/", json={"poolId": 1, "percentile": 0})
    assert response.status_code == 200
    assert response.json() == {"count": 5, "quantile": 10}

    # Test 100th percentile
    response = client.post("/pools/", json={"poolId": 1, "percentile": 100})
    assert response.status_code == 200
    assert response.json() == {"count": 5, "quantile": 50}

    # Test 25th percentile
    response = client.post("/pools/", json={"poolId": 1, "percentile": 25})
    assert response.status_code == 200
    assert response.json() == {"count": 5, "quantile": 20}


def test_empty_pool_values():
    app.dependency_overrides[get_percentile_service] = empty_cache
    client = TestClient(app)

    response = client.post("/pools/create", json={"poolId": 3, "poolValues": []})
    assert response.status_code == 422


def test_large_dataset():
    def cache_with_large_dataset():
        # Create a pool with 1000 values
        large_values = list(range(1000))
        pool = Pool(id=4, values=large_values)
        service = PoolPercentileService()
        service._insert_pool(pool)

        return service

    app.dependency_overrides[get_percentile_service] = cache_with_large_dataset
    client = TestClient(app)

    response = client.post("/pools/", json={"poolId": 4, "percentile": 50})
    assert response.status_code == 200
    assert response.json() == {"count": 1000, "quantile": 499.5}
