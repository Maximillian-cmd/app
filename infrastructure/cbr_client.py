import httpx
import xml.etree.ElementTree as ET
from datetime import date
from typing import List
from domain.entities import CurrencyRate
from application.ports import CurrencyRepository
from config import settings
from infrastructure.redis_cache import RedisCache

class CbrCurrencyRepository(CurrencyRepository):
    def __init__(self, http_client: httpx.AsyncClient, cache: RedisCache):
        self._http_client = http_client
        self._cache = cache

    async def get_rates_on_date(self, target_date: date) -> List[CurrencyRate]:
        # 1. Проверка кэша
        cached = await self._cache.get_rates(target_date)
        if cached is not None:
            return cached

        # 2. Запрос к ЦБ
        date_str = target_date.strftime("%d/%m/%Y")
        response = await self._http_client.get(settings.CBR_DAILY_URL, params={"date_req": date_str})
        response.raise_for_status()

        # 3. Парсинг XML (кодировка cp1251)
        content = response.content.decode(settings.CBR_ENCODING)
        root = ET.fromstring(content)

        rates = []
        for valute in root.findall("Valute"):
            code = valute.find("CharCode").text
            name = valute.find("Name").text or ""
            nominal = int(valute.find("Nominal").text)
            value_str = valute.find("Value").text.replace(",", ".")
            value = float(value_str)

            unit_rate_elem = valute.find("VunitRate")
            if unit_rate_elem is not None:
                unit_rate_str = unit_rate_elem.text.replace(",", ".")
                unit_rate = float(unit_rate_str)
            else:
                unit_rate = value / nominal

            rate = CurrencyRate(
                code=code, name=name, nominal=nominal,
                value=value, unit_rate=unit_rate, date=target_date
            )
            rates.append(rate)

        # 4. Сохранение в кэш
        await self._cache.set_rates(target_date, rates)
        return rates