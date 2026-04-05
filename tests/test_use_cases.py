from datetime import date

import pytest

from application.use_cases import GetCurrencyRates
from domain.entities import CurrencyRate


class StubCurrencyRepository:
    def __init__(self, rates: list[CurrencyRate]) -> None:
        self._rates = rates
        self.last_requested_date: date | None = None

    async def get_rates_on_date(self, target_date: date) -> list[CurrencyRate]:
        self.last_requested_date = target_date
        return self._rates


@pytest.mark.asyncio
async def test_get_currency_rates_returns_all_rates(sample_rates):
    target_date = date(2026, 3, 7)
    repo = StubCurrencyRepository(sample_rates)
    use_case = GetCurrencyRates(repo)

    result = await use_case.execute(target_date)

    assert result == sample_rates
    assert repo.last_requested_date == target_date


@pytest.mark.asyncio
async def test_get_currency_rates_filters_by_currency_code(sample_rates):
    repo = StubCurrencyRepository(sample_rates)
    use_case = GetCurrencyRates(repo)

    result = await use_case.execute(date(2026, 3, 7), "usd")

    assert len(result) == 1
    assert result[0].code == "USD"
    assert result[0].value == 79.15


@pytest.mark.asyncio
async def test_get_currency_rates_raises_when_currency_not_found(sample_rates):
    repo = StubCurrencyRepository(sample_rates)
    use_case = GetCurrencyRates(repo)

    with pytest.raises(ValueError, match="LOL"):
        await use_case.execute(date(2026, 3, 7), "LOL")