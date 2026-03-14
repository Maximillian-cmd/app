from datetime import date
from typing import List, Optional
from redis.asyncio import from_url

from domain.entities import CurrencyRate
from config import settings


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
            except Exception:
                self._enabled = False

    async def close(self):
        if self._client:
            await self._client.aclose()

    def _make_key(self, target_date: date) -> str:
        return f"cbr:rates:{target_date.isoformat()}"

    async def get_rates(self, target_date: date) -> Optional[List[CurrencyRate]]:
        # Redis заглушка. Потом
        return None

    async def set_rates(self, target_date: date, rates: List[CurrencyRate]) -> None:
        # Redis заглушка. Потом
        return