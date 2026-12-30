from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    PROJECT_NAME : str = Field(default="CommerceHub")

    DATABASE_URL : str
    TEST_DATABASE_URL : str | None = None

    JWT_ACCESS_TOKEN_EXPIRE_MINUTES : int = 30
    JWT_SECRET_KEY : str
    JWT_ALGORITHM : str = "HS256"

    RAZORPAY_KEY_SECRET : str | None = None
    RAZORPAY_KEY_ID : str | None = None
    RAZORPAY_WEBHOOK_SECRET : str | None = None

settings = Settings()

PROJECT_NAME = settings.PROJECT_NAME
DATABASE_URL = settings.DATABASE_URL
TEST_DATABASE_URL = settings.TEST_DATABASE_URL

JWT_ACCESS_TOKEN_EXPIRE_MINUTES = settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES
JWT_SECRET_KEY = settings.JWT_SECRET_KEY
JWT_ALGORITHM = settings.JWT_ALGORITHM

RAZORPAY_KEY_SECRET = settings.RAZORPAY_KEY_SECRET
RAZORPAY_KEY_ID = settings.RAZORPAY_KEY_ID
RAZORPAY_WEBHOOK_SECRET = settings.RAZORPAY_WEBHOOK_SECRET



