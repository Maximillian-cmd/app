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
    await app.state.cache.initialize()
    app.state.http_client = httpx.AsyncClient()
    yield

    await app.state.cache.close()
    await app.state.http_client.aclose()


app = FastAPI(
    lifespan=lifespan,
    title="Сервис курсов валют",
    version=settings.VERSION
)

app.include_router(router)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=settings.PORT)