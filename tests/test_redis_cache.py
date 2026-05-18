import json
from datetime import date

import pytest

import infrastructure.redis_cache as redis_cache_module
from infrastructure.redis_cache import RedisCache


class FakeRedisClient:
    def __init__(self) -> None:
        self.storage: dict[str, str] = {}
        self.last_set: tuple[str, str, int | None] | None = None
        self.closed = False
        self.ping_called = False

    async def ping(self) -> bool:
        self.ping_called = True
        return True

    async def get(self, key: str) -> str | None:
        return self.storage.get(key)

    async def set(self, key: str, value: str, ex: int | None = None) -> None:
        self.storage[key] = value
        self.last_set = (key, value, ex)

    async def aclose(self) -> None:
        self.closed = True


@pytest.mark.asyncio
async def test_initialize_enables_cache_with_compose_redis_url(monkeypatch):
    fake_client = FakeRedisClient()

    monkeypatch.setattr(redis_cache_module.settings, "REDIS_MODE", "standalone")
    monkeypatch.setattr(redis_cache_module.settings, "REDIS_URL", "redis://redis:6379")
    monkeypatch.setattr(
        redis_cache_module,
        "from_url",
        lambda url, decode_responses: fake_client,
    )

    cache = RedisCache()
    await cache.initialize()

    assert cache.is_enabled is True
    assert cache.is_connected is True
    assert cache.mode == "standalone"
    assert fake_client.ping_called is True


@pytest.mark.asyncio
async def test_initialize_enables_cache_with_sentinel(monkeypatch):
    fake_client = FakeRedisClient()

    class FakeSentinel:
        def __init__(self, sentinels, **kwargs):
            self.sentinels = sentinels
            self.kwargs = kwargs

        def master_for(self, master_name):
            assert master_name == "mymaster"
            return fake_client

    monkeypatch.setattr(redis_cache_module.settings, "REDIS_MODE", "sentinel")
    monkeypatch.setattr(
        redis_cache_module.settings,
        "REDIS_SENTINELS",
        "redis-node-0:26379,redis-node-1:26379",
    )
    monkeypatch.setattr(redis_cache_module.settings, "REDIS_MASTER_NAME", "mymaster")
    monkeypatch.setattr(redis_cache_module, "Sentinel", FakeSentinel)

    cache = RedisCache()
    await cache.initialize()

    assert cache.is_enabled is True
    assert cache.is_connected is True
    assert cache.mode == "sentinel"
    assert fake_client.ping_called is True


@pytest.mark.asyncio
async def test_set_and_get_rates_round_trip(sample_rates):
    cache = RedisCache()
    fake_client = FakeRedisClient()
    cache._client = fake_client
    cache._enabled = True
    target_date = date(2026, 3, 7)

    await cache.set_rates(target_date, sample_rates)
    result = await cache.get_rates(target_date)

    assert result == sample_rates
    assert fake_client.last_set is not None

    key, payload, ttl = fake_client.last_set
    assert key == "cbr:rates:2026-03-07"
    assert ttl is not None and ttl > 0

    raw_payload = json.loads(payload)
    payload_by_code = {item["code"]: item for item in raw_payload}

    assert payload_by_code["USD"]["value"] == 79.15
    assert payload_by_code["EUR"]["value"] == 91.8391
    assert len(raw_payload) == len(sample_rates)


@pytest.mark.asyncio
async def test_close_resets_cache_state():
    cache = RedisCache()
    fake_client = FakeRedisClient()
    cache._client = fake_client
    cache._enabled = True

    await cache.close()

    assert fake_client.closed is True
    assert cache.is_enabled is False
    assert cache.is_connected is False