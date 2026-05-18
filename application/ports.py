from abc import ABC, abstractmethod
from datetime import date

from domain.entities import CurrencyDynamicRate, CurrencyInfo, CurrencyRate


class CurrencyRepository(ABC):
    @abstractmethod
    async def get_rates_on_date(self, target_date: date) -> list[CurrencyRate]:
        pass

    @abstractmethod
    async def get_currency_dictionary(self) -> list[CurrencyInfo]:
        pass

    @abstractmethod
    async def get_currency_dynamics(
        self, currency_code: str, date_from: date, date_to: date
    ) -> list[CurrencyDynamicRate]:
        pass
