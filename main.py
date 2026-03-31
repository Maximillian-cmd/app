from fastapi import FastAPI
import httpx
import uvicorn
from contextlib import asynccontextmanager

from api.routes import router
from infrastructure.redis_cache import RedisCache
from config import settings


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
        headers={
            "User-Agent": f"{settings.SERVICE_NAME}/{settings.VERSION}"
        },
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


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=settings.PORT)