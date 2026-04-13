from datetime import date

from pydantic import BaseModel


class CurrencyRate(BaseModel):
    code: str
    name: str
    nominal: int
    value: float
    unit_rate: float
    date: date
