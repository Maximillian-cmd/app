from __future__ import annotations

import json
import logging
from datetime import date

from redis.asyncio import Redis, from_url
from redis.asyncio.sentinel import Sentinel

from config import settings
from domain.entities import CurrencyRate
from infrastructure.metrics import metrics_registry

logger = logging.getLogger(__name__)


class RedisCache:
    def __init__(self) -> None:
        self._client: Redis | None = None
        self._sentinel: Sentinel | None = None
        self._enabled: bool = False
        self._mode: str = "disabled"

    @property
    def is_enabled(self) -> bool:
        return self._enabled

    @property
    def is_connected(self) -> bool:
        return self._enabled and self._client is not None

    @property
    def mode(self) -> str:
        return self._mode

    async def initialize(self) -> None:
        redis_mode = settings.REDIS_MODE.lower().strip()

        if redis_mode == "sentinel":
            await self._initialize_sentinel()
            return

        if redis_mode not in {"standalone", "disabled"}:
            logger.warning("Unknown REDIS_MODE=%s, starting without Redis", redis_mode)
            self._mode = "disabled"
            return

        if redis_mode == "disabled" or not settings.REDIS_URL:
            logger.warning("Redis is not configured, starting without it")
            self._mode = "disabled"
            return

        await self._initialize_standalone()

    async def _initialize_standalone(self) -> None:
        if not settings.REDIS_URL:
            logger.warning("REDIS_URL is empty, starting without Redis")
            self._mode = "disabled"
            return

        try:
            self._client = from_url(
                settings.REDIS_URL,
                decode_responses=True,
            )
            await self._client.ping()
            self._enabled = True
            self._mode = "standalone"
            logger.info("Redis standalone cache enabled")
        except Exception:
            self._client = None
            self._enabled = False
            self._mode = "disabled"
            logger.exception("Redis is unavailable, starting without it")

    async def _initialize_sentinel(self) -> None:
        sentinel_hosts = self._parse_sentinel_hosts(settings.REDIS_SENTINELS)

        if not sentinel_hosts:
            logger.warning("REDIS_SENTINELS is empty, starting without Redis Sentinel")
            self._mode = "disabled"
            return

        if not settings.REDIS_MASTER_NAME:
            logger.warning("REDIS_MASTER_NAME is empty, starting without Redis Sentinel")
            self._mode = "disabled"
            return

        try:
            self._sentinel = Sentinel(
                sentinel_hosts,
                password=settings.REDIS_PASSWORD,
                socket_timeout=2.0,
                decode_responses=True,
                ssl=settings.REDIS_SSL,
                db=settings.REDIS_DB,
            )
            self._client = self._sentinel.master_for(settings.REDIS_MASTER_NAME)
            await self._client.ping()
            self._enabled = True
            self._mode = "sentinel"
            logger.info("Redis Sentinel cache enabled")
        except Exception:
            self._client = None
            self._sentinel = None
            self._enabled = False
            self._mode = "disabled"
            logger.exception("Redis Sentinel is unavailable, starting without it")

    def _parse_sentinel_hosts(self, raw_hosts: str | None) -> list[tuple[str, int]]:
        if not raw_hosts:
            return []

        sentinels: list[tuple[str, int]] = []

        for raw_item in raw_hosts.split(","):
            item = raw_item.strip()
            if not item:
                continue

            host, separator, raw_port = item.partition(":")
            if not separator:
                logger.warning("Invalid Redis Sentinel address without port: %s", item)
                continue

            try:
                port = int(raw_port)
            except ValueError:
                logger.warning("Invalid Redis Sentinel port in address: %s", item)
                continue

            sentinels.append((host, port))

        return sentinels

    async def close(self) -> None:
        if self._client is None:
            self._enabled = False
            self._mode = "disabled"
            return

        try:
            await self._client.aclose()
        except Exception:
            logger.exception("Error while closing Redis client")
        finally:
            self._client = None
            self._sentinel = None
            self._enabled = False
            self._mode = "disabled"

    def _make_key(self, target_date: date) -> str:
        return f"cbr:rates:{target_date.isoformat()}"

    async def get_rates(self, target_date: date) -> list[CurrencyRate] | None:
        if not self.is_connected or self._client is None:
            metrics_registry.observe_cache_event(
                mode=self.mode, operation="get", result="disabled"
            )
            return None

        try:
            data = await self._client.get(self._make_key(target_date))
            if not data:
                metrics_registry.observe_cache_event(
                    mode=self.mode, operation="get", result="miss"
                )
                return None

            metrics_registry.observe_cache_event(
                mode=self.mode, operation="get", result="hit"
            )

            raw = json.loads(data)
            if not isinstance(raw, list):
                logger.warning("Invalid Redis payload for %s", target_date)
                return None

            return [CurrencyRate.model_validate(item) for item in raw]
        except Exception:
            metrics_registry.observe_cache_event(
                mode=self.mode, operation="get", result="error"
            )
            logger.exception("Error while reading rates from Redis")
            return None

    async def set_rates(self, target_date: date, rates: list[CurrencyRate]) -> None:
        if not self.is_connected or self._client is None:
            metrics_registry.observe_cache_event(
                mode=self.mode, operation="set", result="disabled"
            )
            return

        try:
            payload = json.dumps(
                [rate.model_dump(mode="json") for rate in rates],
                ensure_ascii=False,
                separators=(",", ":"),
            )
            await self._client.set(
                self._make_key(target_date),
                payload,
                ex=settings.REDIS_CACHE_TTL,
            )
            metrics_registry.observe_cache_event(
                mode=self.mode, operation="set", result="success"
            )
        except Exception:
            metrics_registry.observe_cache_event(
                mode=self.mode, operation="set", result="error"
            )
            logger.exception("Error while writing rates to Redis")
