from datetime import datetime

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query, Request

from application.use_cases import GetCurrencyRates
from config import settings
from infrastructure.cbr_client import CbrCurrencyRepository
from infrastructure.redis_cache import RedisCache

router = APIRouter()


async def get_cache(request: Request) -> RedisCache:
    return request.app.state.cache


async def get_http_client(request: Request) -> httpx.AsyncClient:
    return request.app.state.http_client


async def get_repo(
    http_client: httpx.AsyncClient = Depends(get_http_client),
    cache: RedisCache = Depends(get_cache),
) -> CbrCurrencyRepository:
    return CbrCurrencyRepository(http_client, cache)


@router.get("/info")
async def info():
    return {
        "version": settings.VERSION,
        "service": settings.SERVICE_NAME,
        "author": settings.AUTHOR,
    }


@router.get("/health")
async def health(cache: RedisCache = Depends(get_cache)):
    return {
        "status": "ok",
        "service": settings.SERVICE_NAME,
        "version": settings.VERSION,
        "cache": {
            "mode": cache.mode,
            "configured": settings.REDIS_MODE.lower() == "sentinel"
            or settings.REDIS_URL is not None,
            "enabled": cache.is_enabled,
            "connected": cache.is_connected,
        },
    }


@router.get("/info/currency")
async def currency_rate(
    currency: str | None = Query(None),
    date: str | None = Query(None),
    repo: CbrCurrencyRepository = Depends(get_repo),
):
    if date is None:
        target_date = datetime.now().date()
    else:
        try:
            target_date = datetime.strptime(date, "%Y-%m-%d").date()
        except ValueError as err:
            raise HTTPException(
                status_code=400,
                detail="Неверный формат даты. Используйте YYYY-MM-DD",
            ) from err

    use_case = GetCurrencyRates(repo)

    try:
        rates = await use_case.execute(target_date, currency)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    except httpx.HTTPError as err:
        raise HTTPException(
            status_code=503,
            detail="Внешний сервис курсов валют временно недоступен",
        ) from err

    data: dict[str, float] = {rate.code: rate.value for rate in rates}

    return {
        "service": settings.SERVICE_NAME,
        "data": data,
    }
