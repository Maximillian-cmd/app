import httpx

from api.routes import get_repo, settings
from main import app
from tests.conftest import FakeAppCache


class FakeRepo:
    def __init__(self, rates=None, exc: Exception | None = None):
        self._rates = rates or []
        self._exc = exc

    async def get_rates_on_date(self, target_date):
        if self._exc is not None:
            raise self._exc
        return self._rates


def override_repo(repo):
    async def _override():
        return repo

    return _override


def test_health_returns_cache_state_for_compose_redis(client, monkeypatch):
    monkeypatch.setattr(settings, "REDIS_URL", "redis://redis:6379")
    app.state.cache = FakeAppCache(enabled=True, connected=True)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "currency",
        "version": "1.1.0",
        "cache": {
            "mode": "standalone",
            "configured": True,
            "enabled": True,
            "connected": True,
        },
    }


def test_currency_endpoint_returns_all_rates(client, sample_rates):
    app.dependency_overrides[get_repo] = override_repo(FakeRepo(sample_rates))

    response = client.get("/info/currency", params={"date": "2026-03-07"})

    assert response.status_code == 200

    body = response.json()
    assert body["service"] == "currency"
    assert body["data"]["USD"] == 79.15
    assert body["data"]["EUR"] == 91.8391
    assert body["data"]["AUD"] == 55.6345
    assert body["data"]["JPY"] == 50.2859
    assert len(body["data"]) == len(sample_rates)


def test_currency_endpoint_filters_currency_case_insensitive(client, sample_rates):
    app.dependency_overrides[get_repo] = override_repo(FakeRepo(sample_rates))

    response = client.get(
        "/info/currency",
        params={"date": "2026-03-07", "currency": "usd"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "service": "currency",
        "data": {
            "USD": 79.15,
        },
    }


def test_currency_endpoint_returns_404_for_unknown_currency(client, sample_rates):
    app.dependency_overrides[get_repo] = override_repo(FakeRepo(sample_rates))

    response = client.get(
        "/info/currency",
        params={"date": "2026-03-07", "currency": "LOL"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Валюта LOL не найдена на дату 2026-03-07"


def test_currency_endpoint_returns_503_when_cbr_client_fails(client):
    request = httpx.Request("GET", "http://www.cbr.ru/scripts/XML_daily.asp")
    transport_error = httpx.ReadTimeout("CBR unavailable", request=request)
    app.dependency_overrides[get_repo] = override_repo(FakeRepo(exc=transport_error))

    response = client.get("/info/currency", params={"date": "2026-03-07"})

    assert response.status_code == 503
    assert (
        response.json()["detail"] == "Внешний сервис курсов валют временно недоступен"
    )


def test_liveness_endpoint(client):
    response = client.get("/live")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_readiness_endpoint_is_ready_without_required_redis(client):
    app.state.cache = FakeAppCache(enabled=False, connected=False, mode="disabled")

    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json()["status"] == "ready"


def test_metrics_endpoint_emits_prometheus_text(client):
    client.get("/info")

    response = client.get("/metrics")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/plain")
    body = response.text
    assert "currency_app_info" in body
    assert "currency_http_requests_total" in body
    assert "currency_http_request_duration_seconds_bucket" in body
