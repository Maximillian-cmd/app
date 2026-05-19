from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    VERSION: str = "1.2.2"
    PORT: int = 8000
    AUTHOR: str = "a.golikov1"
    SERVICE_NAME: str = "currency"

    CBR_DAILY_URL: str = "https://www.cbr.ru/scripts/XML_daily.asp"
    CBR_DYNAMIC_URL: str = "https://www.cbr.ru/scripts/XML_dynamic.asp"
    CBR_CURRENCY_LIST_URL: str = "https://www.cbr.ru/scripts/XML_valFull.asp"
    CBR_ENCODING: str = "cp1251"

    REDIS_MODE: str = "standalone"
    REDIS_URL: str | None = None
    REDIS_SENTINELS: str | None = None
    REDIS_MASTER_NAME: str = "mymaster"
    REDIS_PASSWORD: str | None = None
    REDIS_DB: int = 0
    REDIS_SSL: bool = False
    REDIS_CACHE_TTL: int = 3600

    HTTP_CONNECT_TIMEOUT: float = 5.0
    HTTP_READ_TIMEOUT: float = 10.0
    HTTP_WRITE_TIMEOUT: float = 10.0
    HTTP_POOL_TIMEOUT: float = 5.0


settings = Settings()
