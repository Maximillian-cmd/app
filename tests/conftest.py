import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from datetime import date

import pytest
from fastapi.testclient import TestClient

from domain.entities import CurrencyRate
from main import app


class FakeAppCache:
    def __init__(
        self,
        *,
        enabled: bool = False,
        connected: bool = False,
        mode: str = "standalone",
    ) -> None:
        self.is_enabled = enabled
        self.is_connected = connected
        self.mode = mode

    async def close(self) -> None:
        return None


@pytest.fixture
def sample_rates() -> list[CurrencyRate]:
    target_date = date(2026, 3, 7)
    raw_rates = {
        "AUD": 55.6345,
        "AZN": 46.5588,
        "DZD": 60.3106,
        "GBP": 105.4515,
        "AMD": 20.9774,
        "BHD": 210.4599,
        "BYN": 27.0515,
        "BOB": 11.4544,
        "BRL": 15.0923,
        "HUF": 23.4137,
        "VND": 31.588,
        "HKD": 10.1383,
        "GEL": 28.8668,
        "DKK": 12.3074,
        "AED": 21.5521,
        "USD": 79.15,
        "EUR": 91.8391,
        "EGP": 15.7802,
        "INR": 86.3302,
        "IDR": 46.8731,
        "IRR": 58.8139,
        "KZT": 16.0431,
        "CAD": 57.8709,
        "QAR": 21.7445,
        "KGS": 90.5089,
        "CNY": 11.4368,
        "CUP": 32.9792,
        "MDL": 45.6488,
        "MNT": 22.1949,
        "NGN": 57.0472,
        "NZD": 46.7579,
        "NOK": 82.0012,
        "OMR": 205.8518,
        "PLN": 21.4139,
        "SAR": 21.1067,
        "RON": 17.9964,
        "XDR": 108.0374,
        "SGD": 61.9472,
        "TJS": 82.664,
        "THB": 24.9244,
        "BDT": 64.6518,
        "TRY": 18.0079,
        "TMT": 22.6143,
        "UZS": 64.9236,
        "UAH": 18.0679,
        "CZK": 37.7174,
        "SEK": 86.0331,
        "CHF": 101.2278,
        "ETB": 50.7397,
        "RSD": 78.2698,
        "ZAR": 47.6337,
        "KRW": 54.0531,
        "JPY": 50.2859,
        "MMK": 37.6905,
    }

    return [
        CurrencyRate(
            code=code,
            name=code,
            nominal=1,
            value=value,
            unit_rate=value,
            date=target_date,
        )
        for code, value in raw_rates.items()
    ]


@pytest.fixture
def client() -> TestClient:
    with TestClient(app) as test_client:
        yield test_client
        app.dependency_overrides.clear()