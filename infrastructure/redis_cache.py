from __future__ import annotations

import json
import logging
from datetime import date
from typing import List, Optional

from redis.asyncio import from_url

from domain.entities import CurrencyRate
from config import settings

logger = logging.getLogger(__name__)


class RedisCache:
    def __init__(self) -> None:
        self._client: Redis | None = None
        self._enabled: bool = False

    @property
    def is_enabled(self) -> bool:
        return self._enabled

    @property
    def is_connected(self) -> bool:
        return self._enabled and self._client is not None

    async def initialize(self) -> None:
        if not settings.REDIS_URL:
            logger.warning("Redis недоступен, запускаем приложение без него")
            return

        try:
            self._client = from_url(
                settings.REDIS_URL,
                decode_responses=True,
            )
            await self._client.ping()
            self._enabled = True
            logger.info("Redis cache enabled")
        except Exception:
            self._client = None
            self._enabled = False
            logger.exception("Redis недоступен, запускаем приложение без него")

    async def close(self) -> None:
        if self._client is None:
            return

        try:
            await self._client.aclose()
        except Exception:
            logger.exception("Ошибка при закрытии Redis-клиента")
        finally:
            self._client = None
            self._enabled = False

    def _make_key(self, target_date: date) -> str:
        return f"cbr:rates:{target_date.isoformat()}"

    async def get_rates(self, target_date: date) -> Optional[List[CurrencyRate]]:
        if not self.is_connected or self._client is None:
            return None

        try:
            data = await self._client.get(self._make_key(target_date))
            if not data:
                return None

            raw = json.loads(data)
            if not isinstance(raw, list):
                logger.warning("Неверный формат данных в Redis для %s", target_date)
                return None

            return [CurrencyRate.model_validate(item) for item in raw]
        except Exception:
            logger.exception("Ошибка чтения кэша из Redis")
            return None

    async def set_rates(self, target_date: date, rates: List[CurrencyRate]) -> None:
        if not self.is_connected or self._client is None:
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
        except Exception:
            logger.exception("Ошибка записи кэша в Redis")