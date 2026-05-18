from datetime import date

from application.ports import CurrencyRepository
from domain.entities import CurrencyDynamicRate, CurrencyInfo, CurrencyRate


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


class GetCurrencyDictionary:
    def __init__(self, repo: CurrencyRepository):
        self._repo = repo

    async def execute(self) -> list[CurrencyInfo]:
        return await self._repo.get_currency_dictionary()


class GetCurrencyDynamics:
    def __init__(self, repo: CurrencyRepository):
        self._repo = repo

    async def execute(
        self, currency_code: str, date_from: date, date_to: date
    ) -> list[CurrencyDynamicRate]:
        if date_from > date_to:
            raise ValueError("date_from не может быть позже date_to")

        return await self._repo.get_currency_dynamics(
            currency_code=currency_code,
            date_from=date_from,
            date_to=date_to,
        )


class ConvertCurrency:
    def __init__(self, repo: CurrencyRepository):
        self._repo = repo

    async def execute(
        self,
        *,
        amount: float,
        from_currency: str,
        to_currency: str,
        target_date: date,
    ) -> dict[str, float | str]:
        if amount <= 0:
            raise ValueError("amount должен быть больше 0")

        rates = await self._repo.get_rates_on_date(target_date)
        rub_rates = {rate.code.upper(): rate.unit_rate for rate in rates}
        rub_rates["RUB"] = 1.0

        source = from_currency.upper()
        target = to_currency.upper()

        if source not in rub_rates:
            raise ValueError(f"Валюта {from_currency} не найдена на дату {target_date}")
        if target not in rub_rates:
            raise ValueError(f"Валюта {to_currency} не найдена на дату {target_date}")

        result = amount * rub_rates[source] / rub_rates[target]

        return {
            "amount": amount,
            "from": source,
            "to": target,
            "result": round(result, 6),
            "date": target_date.isoformat(),
            "source_unit_rate_rub": rub_rates[source],
            "target_unit_rate_rub": rub_rates[target],
        }
