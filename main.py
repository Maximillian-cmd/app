from contextlib import asynccontextmanager

import httpx
import uvicorn
from fastapi import FastAPI, Request

from api.routes import router
from config import settings
from infrastructure.metrics import metrics_registry
from infrastructure.redis_cache import RedisCache


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.cache = RedisCache()

    app.state.http_client = httpx.AsyncClient(
        timeout=httpx.Timeout(
            connect=settings.HTTP_CONNECT_TIMEOUT,
            read=settings.HTTP_READ_TIMEOUT,
            write=settings.HTTP_WRITE_TIMEOUT,
            pool=settings.HTTP_POOL_TIMEOUT,
        ),
        headers={"User-Agent": f"{settings.SERVICE_NAME}/{settings.VERSION}"},
    )

    await app.state.cache.initialize()
    yield

    await app.state.cache.close()
    await app.state.http_client.aclose()


app = FastAPI(
    lifespan=lifespan,
    title="Сервис курсов валют",
    version=settings.VERSION,
)

app.include_router(router)


@app.middleware("http")
async def collect_http_metrics(request: Request, call_next):
    metrics_registry.start_http_request()
    started_at = metrics_registry.start_timer()
    status_code = 500

    try:
        response = await call_next(request)
        status_code = response.status_code
        return response
    finally:
        route = request.scope.get("route")
        path = getattr(route, "path", request.url.path)
        metrics_registry.observe_http_request(
            method=request.method,
            path=path,
            status_code=status_code,
            duration_seconds=metrics_registry.start_timer() - started_at,
        )


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=settings.PORT)
