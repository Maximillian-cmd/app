from datetime import date

from application.ports import CurrencyRepository
from domain.entities import CurrencyRate


class GetCurrencyRates:
    def __init__(self, repo: CurrencyRepository):
        self._repo = repo

    async def execute(
        self, target_date: date, currency_code: str | None = None
    ) -> list[CurrencyRate]:

        rates = await self._repo.get_rates_on_date(target_date)

        if currency_code:
            filtered = [r for r in rates if r.code.upper() == currency_code.upper()]

            if not filtered:
                raise ValueError(
                    f"Валюта {currency_code} не найдена на дату {target_date}"
                )

            return filtered

        return rates
