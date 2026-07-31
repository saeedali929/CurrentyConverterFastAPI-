from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "sqlite:///./currency.db"
    exchange_api_base_url: str = "https://open.er-api.com/v6/latest"
    exchange_api_key: str = ""
    rate_cache_ttl_seconds: int = 300

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
