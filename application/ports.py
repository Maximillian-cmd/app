from abc import ABC, abstractmethod
from datetime import date
from typing import List
from domain.entities import CurrencyRate

class CurrencyRepository(ABC):
    @abstractmethod
    async def get_rates_on_date(self, target_date: date) -> List[CurrencyRate]:
        pass