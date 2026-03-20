import json
import logging
from datetime import date
from typing import List, Optional

from redis.asyncio import from_url

from domain.entities import CurrencyRate
from config import settings

logger = logging.getLogger(__name__)


class RedisCache:
    def __init__(self):
        self._client = None
        self._enabled = False

    async def initialize(self):
        if settings.REDIS_URL:
            try:
                self._client = await from_url(settings.REDIS_URL, decode_responses=True)
                await self._client.ping()
                self._enabled = True
                logger.info("Redis cache: подключение успешно")
            except Exception as exc:
                self._client = None
                self._enabled = False
                logger.warning("Redis недоступен, продолжаем без кэша: %s", exc)
        else:
            logger.info("REDIS_URL не задан — кеш отключён")

    async def close(self):
        if self._client:
            try:
                await self._client.aclose()
            except Exception:
                logger.exception("Ошибка при закрытии Redis клиента")
        self._client = None
        self._enabled = False

    def _make_key(self, target_date: date) -> str:
        return f"cbr:rates:{target_date.isoformat()}"

    async def get_rates(self, target_date: date) -> Optional[List[CurrencyRate]]:
        if not self._enabled:
            return None

        key = self._make_key(target_date)
        try:
            data = await self._client.get(key)
            if not data:
                return None

            raw = json.loads(data)
            return [CurrencyRate(**item) for item in raw]
        except Exception as exc:
            # Логируем, но работаем без кэша
            logger.warning("Не удалось прочитать из Redis (игнорируем кэш): %s", exc)
            return None

    async def set_rates(self, target_date: date, rates: List[CurrencyRate]) -> None:
        if not self._enabled:
            return

        key = self._make_key(target_date)
        try:
            payload = json.dumps([r.model_dump() for r in rates], ensure_ascii=False)
            await self._client.set(key, payload, ex=settings.REDIS_CACHE_TTL)
        except Exception as exc:
            logger.warning("Не удалось записать в Redis (пропускаем): %s", exc)
            return