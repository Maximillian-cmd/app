from pydantic import BaseModel
from datetime import date

class CurrencyRate(BaseModel):
    code: str
    name: str
    nominal: int
    value: float
    unit_rate: float
    date: date