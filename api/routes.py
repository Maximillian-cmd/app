from fastapi import APIRouter, Query, HTTPException, Depends, Request
from datetime import datetime
from typing import Optional, Dict
import httpx

from application.use_cases import GetCurrencyRates
from infrastructure.cbr_client import CbrCurrencyRepository
from infrastructure.redis_cache import RedisCache
from config import settings

router = APIRouter()


async def get_cache(request: Request) -> RedisCache:
    return request.app.state.cache


async def get_http_client(request: Request) -> httpx.AsyncClient:
    return request.app.state.http_client


async def get_repo(
    http_client: httpx.AsyncClient = Depends(get_http_client),
    cache: RedisCache = Depends(get_cache)
) -> CbrCurrencyRepository:
    return CbrCurrencyRepository(http_client, cache)


@router.get("/info")
async def info():
    return {
        "version": settings.VERSION,
        "service": settings.SERVICE_NAME,
        "author": settings.AUTHOR
    }


@router.get("/info/currency")
async def currency_rate(
    currency: Optional[str] = Query(None, description="Код валюты (ISO 4217), например USD"),
    date: Optional[str] = Query(None, description="Дата в формате YYYY-MM-DD"),
    repo: CbrCurrencyRepository = Depends(get_repo)
):
    # Определение целевой даты
    if date is None:
        target_date = datetime.now().date()
    else:
        try:
            target_date = datetime.strptime(date, "%Y-%m-%d").date()
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail="Неверный формат даты. Используйте YYYY-MM-DD"
            )

    use_case = GetCurrencyRates(repo)

    try:
        rates = await use_case.execute(target_date, currency)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except httpx.HTTPError:
        raise HTTPException(
            status_code=503,
            detail="Внешний сервис курсов валют временно недоступен"
        )

    data: Dict[str, float] = {rate.code: rate.unit_rate for rate in rates}

    return {
        "service": settings.SERVICE_NAME,
        "date": target_date.isoformat(),
        "data": data
    }