from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    VERSION: str = "1.0.0"
    PORT: int = 8000
    AUTHOR: str = "a.golikov1"
    SERVICE_NAME: str = "currency"

    CBR_DAILY_URL: str = "http://www.cbr.ru/scripts/XML_daily.asp"
    CBR_ENCODING: str = "cp1251"

    REDIS_URL: str | None = None
    REDIS_CACHE_TTL: int = 3600


settings = Settings()