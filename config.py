from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    VERSION: str = "1.1.0"
    PORT: int = 8000
    AUTHOR: str = "a.golikov1"
    SERVICE_NAME: str = "currency"

    CBR_DAILY_URL: str = "http://www.cbr.ru/scripts/XML_daily.asp"
    CBR_ENCODING: str = "cp1251"

    REDIS_URL: str | None = None
    REDIS_CACHE_TTL: int = 3600

    HTTP_CONNECT_TIMEOUT: float = 5.0
    HTTP_READ_TIMEOUT: float = 10.0
    HTTP_WRITE_TIMEOUT: float = 10.0
    HTTP_POOL_TIMEOUT: float = 5.0


settings = Settings()
