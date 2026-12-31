from functools import cached_property, lru_cache
from urllib.parse import quote

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.models import Fine, ParkingPlace, ParkingSession, Rate, User  # noqa: F401


class DatabaseSettings(BaseSettings):
    user: str
    password: SecretStr
    db: str
    host: str = "localhost"
    port: int = 5432

    model_config = SettingsConfigDict(env_prefix="POSTGRES_", env_file=".env", extra="ignore")

    @property
    def url(self) -> str:
        user = quote(self.user, safe="")
        db = quote(self.db, safe="")
        password = quote(self.password.get_secret_value(), safe="")
        return f"postgresql+asyncpg://{user}:{password}@{self.host}:{self.port}/{db}"


class JWTSettings(BaseSettings):
    secret_key: SecretStr
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 30

    model_config = SettingsConfigDict(env_prefix="JWT_", env_file=".env", extra="ignore")


class RedisSettings(BaseSettings):
    host: str = "localhost"
    port: int = 6379
    db: int = 0
    password: SecretStr | None = None

    model_config = SettingsConfigDict(env_prefix="REDIS_", env_file=".env", extra="ignore")

    @cached_property
    def url(self) -> str:
        if self.password is None:
            return f"redis://{self.host}:{self.port}/{self.db}"

        password = quote(self.password.get_secret_value(), safe="")
        return f"redis://:{password}@{self.host}:{self.port}/{self.db}"


class AppSettings(BaseSettings):
    default_currency: str = "USD"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @field_validator("default_currency")
    @classmethod
    def validate_currency(cls, currency: str) -> str:
        code = currency.strip().upper()
        if len(code) != 3 or not code.isalpha():
            raise ValueError("Currency must be a 3-letter code")
        return code


@lru_cache
def get_database_settings() -> DatabaseSettings:
    return DatabaseSettings()


@lru_cache
def get_jwt_settings() -> JWTSettings:
    return JWTSettings()


@lru_cache
def get_redis_settings() -> RedisSettings:
    return RedisSettings()


@lru_cache
def get_app_settings() -> AppSettings:
    return AppSettings()


jwt_settings = get_jwt_settings()
SECRET_KEY = jwt_settings.secret_key.get_secret_value()
ALGORITHM = jwt_settings.algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = jwt_settings.access_token_expire_minutes
REFRESH_TOKEN_EXPIRE_DAYS = jwt_settings.refresh_token_expire_days


database_settings = get_database_settings()
DATABASE_URL = database_settings.url
engine = create_async_engine(DATABASE_URL, echo=True)
async_session_maker = async_sessionmaker(engine, expire_on_commit=False)


def create_redis() -> Redis:
    redis_settings = get_redis_settings()
    return Redis.from_url(
        redis_settings.url,
        decode_responses=True,
        socket_timeout=2,
        socket_connect_timeout=2,
    )


app_settings = get_app_settings()
