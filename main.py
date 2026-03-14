from fastapi import FastAPI
import uvicorn

from api.routes import router
from config import settings

app = FastAPI(
    title="Сервис курсов валют",
    version=settings.VERSION
)

app.include_router(router)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=settings.PORT)