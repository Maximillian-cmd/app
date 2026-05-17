from datetime import date as date_type
from datetime import datetime

import httpx
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response

from application.use_cases import (
    ConvertCurrency,
    GetCurrencyDictionary,
    GetCurrencyDynamics,
    GetCurrencyRates,
)
from config import settings
from domain.entities import CurrencyDynamicRate, CurrencyRate
from infrastructure.cbr_client import CbrCurrencyRepository
from infrastructure.metrics import metrics_registry
from infrastructure.redis_cache import RedisCache

router = APIRouter()


def _parse_date_param(value: str | None) -> date_type:
    if value is None:
        return datetime.now().date()

    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError as err:
        raise HTTPException(
            status_code=400,
            detail="Неверный формат даты. Используйте YYYY-MM-DD",
        ) from err


def _rate_payload(rate: CurrencyRate) -> dict[str, str | int | float]:
    return {
        "code": rate.code,
        "name": rate.name,
        "nominal": rate.nominal,
        "value": rate.value,
        "unit_rate": rate.unit_rate,
        "date": rate.date.isoformat(),
    }


def _dynamic_payload(rate: CurrencyDynamicRate) -> dict[str, str | int | float]:
    return {
        "date": rate.date.isoformat(),
        "nominal": rate.nominal,
        "value": rate.value,
        "unit_rate": rate.unit_rate,
    }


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


@router.get("/live")
async def live():
    return {
        "status": "ok",
        "service": settings.SERVICE_NAME,
        "version": settings.VERSION,
    }


@router.get("/ready")
async def ready(request: Request, cache: RedisCache = Depends(get_cache)):
    cache_required = (
        settings.REDIS_MODE.lower() == "sentinel" or settings.REDIS_URL is not None
    )
    http_client_ready = getattr(request.app.state, "http_client", None) is not None
    cache_ready = not cache_required or cache.is_connected

    if not http_client_ready or not cache_ready:
        raise HTTPException(
            status_code=503,
            detail={
                "status": "not_ready",
                "http_client": http_client_ready,
                "cache": {
                    "required": cache_required,
                    "connected": cache.is_connected,
                    "mode": cache.mode,
                },
            },
        )

    return {
        "status": "ready",
        "service": settings.SERVICE_NAME,
        "version": settings.VERSION,
        "cache": {
            "required": cache_required,
            "connected": cache.is_connected,
            "mode": cache.mode,
        },
    }


@router.get("/metrics", include_in_schema=False)
async def metrics():
    return Response(
        content=metrics_registry.render(),
        media_type="text/plain; version=0.0.4; charset=utf-8",
    )


@router.get("/info/currencies")
async def currency_dictionary(repo: CbrCurrencyRepository = Depends(get_repo)):
    try:
        currencies = await GetCurrencyDictionary(repo).execute()
    except httpx.HTTPError as err:
        raise HTTPException(
            status_code=503,
            detail="Справочник валют ЦБ временно недоступен",
        ) from err

    return {
        "service": settings.SERVICE_NAME,
        "count": len(currencies),
        "data": [currency.model_dump() for currency in currencies],
    }


@router.get("/info/currency/history")
async def currency_history(
    currency: str = Query(..., min_length=3, max_length=3, pattern="^[A-Za-z]{3}$"),
    date_from: date_type = Query(...),
    date_to: date_type = Query(...),
    repo: CbrCurrencyRepository = Depends(get_repo),
):
    use_case = GetCurrencyDynamics(repo)

    try:
        points = await use_case.execute(currency, date_from, date_to)
    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err)) from err
    except httpx.HTTPError as err:
        raise HTTPException(
            status_code=503,
            detail="Динамика курса ЦБ временно недоступна",
        ) from err

    return {
        "service": settings.SERVICE_NAME,
        "currency": currency.upper(),
        "date_from": date_from.isoformat(),
        "date_to": date_to.isoformat(),
        "count": len(points),
        "data": [_dynamic_payload(point) for point in points],
        "chart": [
            {"x": point.date.isoformat(), "y": point.unit_rate} for point in points
        ],
    }


@router.get("/info/convert")
async def convert_currency(
    amount: float = Query(..., gt=0),
    from_currency: str = Query(
        ..., alias="from", min_length=3, max_length=3, pattern="^[A-Za-z]{3}$"
    ),
    to_currency: str = Query(
        "RUB", alias="to", min_length=3, max_length=3, pattern="^[A-Za-z]{3}$"
    ),
    date: str | None = Query(None),
    repo: CbrCurrencyRepository = Depends(get_repo),
):
    target_date = _parse_date_param(date)

    try:
        result = await ConvertCurrency(repo).execute(
            amount=amount,
            from_currency=from_currency,
            to_currency=to_currency,
            target_date=target_date,
        )
    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err)) from err
    except httpx.HTTPError as err:
        raise HTTPException(
            status_code=503,
            detail="Внешний сервис курсов валют временно недоступен",
        ) from err

    return {
        "service": settings.SERVICE_NAME,
        "data": result,
    }


@router.get("/info/currency")
async def currency_rate(
    currency: str | None = Query(
        None, min_length=3, max_length=3, pattern="^[A-Za-z]{3}$"
    ),
    date: str | None = Query(None),
    repo: CbrCurrencyRepository = Depends(get_repo),
):
    target_date = _parse_date_param(date)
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
    detailed: dict[str, dict[str, str | int | float]] = {
        rate.code: _rate_payload(rate) for rate in rates
    }

    return {
        "service": settings.SERVICE_NAME,
        "data": data,
        "rates": detailed,
    }
