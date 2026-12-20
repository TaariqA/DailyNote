from typing import ClassVar

from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from fastapi.security import OAuth2PasswordBearer


class Settings(BaseSettings):
    app_name: str = "DailyNote"
    environment: str = "development"
    debug: bool = True

    database_url:str = Field(..., alias="DB_LINK")
    secret_key:str = Field(..., alias="JWT_SECRET_KEY")
    gemini_key:str = Field(..., alias="GEMINI_API_KEY")
    jwt_algorithm: str = "HS256"
    oauth2_scheme: ClassVar[OAuth2PasswordBearer] = OAuth2PasswordBearer(tokenUrl="login")
    access_token_expire_minutes: int = 30

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )



settings = Settings()  #pyright:ignore[reportCallIssue]  #Values are loaded from environment variables.