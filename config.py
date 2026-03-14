from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    VERSION: str = "1.0.0"
    PORT: int = 8000
    AUTHOR: str = "a.golikov1"
    SERVICE_NAME: str = "currency"

settings = Settings()