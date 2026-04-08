from pydantic import BaseModel
from enum import Enum
import os

class EnvironmentOptions(Enum):
    DEVELOPMENT = 1
    PRODUCTION = 4

    @classmethod
    def get(cls, env: str):
        for option in cls:
            if option.name.lower() == env.lower():
                return option
        raise ValueError(f"Invalid environment option: {env}")


class EnvironmentSettings(BaseModel):
    # change the development mode from here
    ENVIRONMENT: EnvironmentOptions = EnvironmentOptions.get(os.environ.get("ENVIRONMENT", "development"))


class DatabaseSettings(BaseModel):
    DATABASE_POOL_RECYCLE: int = int(os.environ.get("DATABASE_POOL_RECYCLE", 300))  # 5 minutes
    DATABASE_POOL_SIZE: int = int(os.environ.get("DATABASE_POOL_SIZE", 2))  # Reduced from 5
    DATABASE_POOL_OVERFLOW: int = int(os.environ.get("DATABASE_POOL_OVERFLOW", 5))  # Reduced from 10
    DATABASE_POOL_TIMEOUT: int = int(os.environ.get("DATABASE_POOL_TIMEOUT", 30))  # 30 seconds timeout

class BaseConfig(EnvironmentSettings, DatabaseSettings):
    JWT_SECRET: str = os.environ.get("JWT_SECRET", "dev-secret-change-me")
    ALGORITHM: str = os.environ.get("JWT_ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.environ.get("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    STRIPE_SECRET_KEY: str | None = os.environ.get("STRIPE_SECRET_KEY")
    STRIPE_WEBHOOK_SECRET: str | None = os.environ.get("STRIPE_WEBHOOK_SECRET")
    APP_URL: str = os.environ.get("APP_URL", "http://localhost:3000")

    def get_environment(self):
        if self.ENVIRONMENT == EnvironmentOptions.DEVELOPMENT:
            return DevConfig()
        elif self.ENVIRONMENT == EnvironmentOptions.PRODUCTION:
            return ProdConfig()

        raise DevConfig()

class DevConfig(BaseConfig):
    DATABASE_URL: str = os.environ.get("DEVELOPMENT_DATABASE_URL")

class ProdConfig(BaseConfig):
    DATABASE_URL: str = os.environ.get("PRODUCTION_DATABASE_URL")


MySettings = BaseConfig().get_environment()
