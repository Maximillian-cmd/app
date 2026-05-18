from datetime import date

from pydantic import BaseModel


class CurrencyRate(BaseModel):
    code: str
    name: str
    nominal: int
    value: float
    unit_rate: float
    date: date


class CurrencyInfo(BaseModel):
    code: str
    cbr_id: str
    num_code: str | None = None
    name: str
    eng_name: str | None = None
    nominal: int = 1
    parent_code: str | None = None


class CurrencyDynamicRate(BaseModel):
    code: str
    cbr_id: str
    nominal: int
    value: float
    unit_rate: float
    date: date
