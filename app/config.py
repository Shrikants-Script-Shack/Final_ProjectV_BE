from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    MONGODB_URI: str
    DATABASE_NAME: str = "vtissue"
    FRONTEND_URL: str = "http://localhost:3000"
    PORT: int = 8000
    JWT_SECRET: str = "change-me-in-production"
    JWT_EXPIRY_HOURS: int = 72
    ALLOWED_HOSTS: str = "localhost,127.0.0.1"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
