from functools import lru_cache

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PORT: int = 9000
    HOST: str = "0.0.0.0"
    GMAIL_CLIENT_ID: SecretStr
    GMAIL_CLIENT_SECRET: SecretStr
    GMAIL_REFRESH_TOKEN: SecretStr
    EMAIL_FROM: str
    JWT_SECRET_KEY: SecretStr

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("JWT_SECRET_KEY")
    @classmethod
    def validate_jwt_secret_key(cls, value: SecretStr) -> SecretStr:
        if len(value.get_secret_value().encode("utf-8")) < 32:
            raise ValueError("JWT_SECRET_KEY must be at least 32 bytes long.")
        return value

class DBSettings(BaseSettings):
    DATABASE_URL: str
    # DATABASE_USERNAME: str
    # DATABASE_PASSWORD: str
    # DATABASE_HOST: str
    # DATABASE_PORT: int
    # DATABASE_NAME: str
    # DRIVER: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

@lru_cache
def get_settings() -> Settings:
    return Settings()

@lru_cache
def get_db_settings() -> DBSettings:
    return DBSettings()