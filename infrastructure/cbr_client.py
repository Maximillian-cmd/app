import logging
import xml.etree.ElementTree as ET
from datetime import date, datetime

import httpx

from application.ports import CurrencyRepository
from config import settings
from domain.entities import CurrencyDynamicRate, CurrencyInfo, CurrencyRate
from infrastructure.metrics import metrics_registry
from infrastructure.redis_cache import RedisCache

logger = logging.getLogger(__name__)


def _text(element: ET.Element, name: str, default: str = "") -> str:
    child = element.find(name)
    if child is None or child.text is None:
        return default
    return child.text.strip()


def _parse_cbr_float(value: str) -> float:
    return float(value.replace(",", "."))


def _parse_cbr_record_date(value: str) -> date:
    for date_format in ("%d.%m.%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(value, date_format).date()
        except ValueError:
            continue
    raise ValueError(f"Unsupported CBR date format: {value}")


class CbrCurrencyRepository(CurrencyRepository):
    def __init__(self, http_client: httpx.AsyncClient, cache: RedisCache):
        self._http_client = http_client
        self._cache = cache

    async def get_rates_on_date(self, target_date: date) -> list[CurrencyRate]:
        # 1. Проверка кэша
        try:
            cached = await self._cache.get_rates(target_date)
            if cached is not None:
                logger.debug("Данные для %s взяты из кэша", target_date)
                return cached
        except Exception:
            logger.exception("Ошибка чтения кэша (игнорируем)")

        # 2. Запрос к ЦБ
        date_str = target_date.strftime("%d/%m/%Y")
        logger.debug("Запрос в ЦБ за датой %s", date_str)

        started_at = metrics_registry.start_timer()
        try:
            response = await self._http_client.get(
                settings.CBR_DAILY_URL, params={"date_req": date_str}
            )
            response.raise_for_status()
            metrics_registry.observe_cbr_request(
                result="success",
                duration_seconds=metrics_registry.start_timer() - started_at,
            )
        except Exception:
            metrics_registry.observe_cbr_request(
                result="error",
                duration_seconds=metrics_registry.start_timer() - started_at,
            )
            raise

        # 3. Парсинг XML
        content = response.content.decode(settings.CBR_ENCODING)
        root = ET.fromstring(content)

        rates: list[CurrencyRate] = []

        for valute in root.findall("Valute"):
            try:
                code = _text(valute, "CharCode").upper()
                name = _text(valute, "Name")
                nominal = int(_text(valute, "Nominal", "1"))
                value = _parse_cbr_float(_text(valute, "Value"))

                unit_rate_raw = _text(valute, "VunitRate")
                unit_rate = (
                    _parse_cbr_float(unit_rate_raw)
                    if unit_rate_raw
                    else value / nominal
                )

                rates.append(
                    CurrencyRate(
                        code=code,
                        name=name,
                        nominal=nominal,
                        value=value,
                        unit_rate=unit_rate,
                        date=target_date,
                    )
                )

            except Exception:
                logger.exception("Ошибка парсинга валюты, пропускаем")

        # 4. Сохранение в кэш
        try:
            await self._cache.set_rates(target_date, rates)
        except Exception:
            logger.exception("Ошибка записи в кэш (игнорируем)")

        return rates

    async def get_currency_dictionary(self) -> list[CurrencyInfo]:
        response = await self._http_client.get(settings.CBR_CURRENCY_LIST_URL)
        response.raise_for_status()

        root = ET.fromstring(response.content.decode(settings.CBR_ENCODING))
        currencies: list[CurrencyInfo] = []

        for item in root.findall("Item"):
            code = _text(item, "ISO_Char_Code").upper()
            if not code:
                continue

            nominal_raw = _text(item, "Nominal", "1")
            currencies.append(
                CurrencyInfo(
                    code=code,
                    cbr_id=item.attrib.get("ID", ""),
                    num_code=_text(item, "ISO_Num_Code") or None,
                    name=_text(item, "Name"),
                    eng_name=_text(item, "EngName") or None,
                    nominal=int(nominal_raw) if nominal_raw.isdigit() else 1,
                    parent_code=_text(item, "ParentCode") or None,
                )
            )

        return sorted(currencies, key=lambda currency: currency.code)

    async def get_currency_dynamics(
        self, currency_code: str, date_from: date, date_to: date
    ) -> list[CurrencyDynamicRate]:
        currency = await self._find_currency(currency_code)
        if currency is None:
            raise ValueError(f"Валюта {currency_code} не найдена в справочнике ЦБ")

        response = await self._http_client.get(
            settings.CBR_DYNAMIC_URL,
            params={
                "date_req1": date_from.strftime("%d/%m/%Y"),
                "date_req2": date_to.strftime("%d/%m/%Y"),
                "VAL_NM_RQ": currency.cbr_id,
            },
        )
        response.raise_for_status()

        root = ET.fromstring(response.content.decode(settings.CBR_ENCODING))
        points: list[CurrencyDynamicRate] = []

        for record in root.findall("Record"):
            try:
                nominal = int(_text(record, "Nominal", "1"))
                value = _parse_cbr_float(_text(record, "Value"))
                unit_rate_raw = _text(record, "VunitRate")
                unit_rate = (
                    _parse_cbr_float(unit_rate_raw)
                    if unit_rate_raw
                    else value / nominal
                )

                points.append(
                    CurrencyDynamicRate(
                        code=currency.code,
                        cbr_id=currency.cbr_id,
                        nominal=nominal,
                        value=value,
                        unit_rate=unit_rate,
                        date=_parse_cbr_record_date(record.attrib["Date"]),
                    )
                )
            except Exception:
                logger.exception("Ошибка парсинга динамики валюты, пропускаем")

        return points

    async def _find_currency(self, currency_code: str) -> CurrencyInfo | None:
        code = currency_code.upper()
        for currency in await self.get_currency_dictionary():
            if currency.code == code:
                return currency
        return None
