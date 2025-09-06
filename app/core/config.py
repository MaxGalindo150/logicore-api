import os
from typing import Any, Dict, List, Optional, Union

from pydantic import AnyHttpUrl, PostgresDsn, field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "logicore API"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = "A scalable FastAPI application"
    API_V1_STR: str = "/api/v1"
    
    # Environment
    DEBUG: bool = False
    ENVIRONMENT: str = "development"
    
    # Security
    SECRET_KEY: str = "your-super-secret-key-change-this-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days
    
    # CORS
    BACKEND_CORS_ORIGINS: Union[str, List[AnyHttpUrl]] = ""
    ALLOWED_HOSTS: Union[str, List[str]] = "localhost,127.0.0.1"

    @field_validator("ALLOWED_HOSTS", mode="after")
    @classmethod
    def assemble_allowed_hosts(cls, v: Union[str, List[str]]) -> List[str]:
        if v is None or v == "":
            return ["localhost", "127.0.0.1"]
        if isinstance(v, str):
            # Remove quotes if present
            v = v.strip('\'"')
            
            # Handle JSON-like string with brackets
            if v.startswith("[") and v.endswith("]"):
                # Remove brackets and split by comma
                v = v[1:-1]
                return [i.strip().strip('\'"') for i in v.split(",") if i.strip()]
            
            # Handle comma-separated string
            return [i.strip().strip('\'"') for i in v.split(",") if i.strip()]
        if isinstance(v, list):
            return [str(item) for item in v]
        return ["localhost", "127.0.0.1"]

    @field_validator("BACKEND_CORS_ORIGINS", mode="after")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if v is None or v == "":
            return []
        if isinstance(v, str):
            # Remove quotes if present
            v = v.strip('\'"')
            
            # Handle JSON-like string with brackets
            if v.startswith("[") and v.endswith("]"):
                # Remove brackets and split by comma
                v = v[1:-1]
                return [i.strip().strip('\'"') for i in v.split(",") if i.strip()]
            
            # Handle comma-separated string
            return [i.strip().strip('\'"') for i in v.split(",") if i.strip()]
        if isinstance(v, list):
            return [str(item) for item in v]
        return []

    # Database
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "password"
    POSTGRES_DB: str = "logicore_api"
    POSTGRES_PORT: str = "5432"
    
    DATABASE_URL: Optional[PostgresDsn] = None

    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def assemble_db_connection(cls, v: Optional[str], info) -> Any:
        if isinstance(v, str):
            return v
        values = info.data if hasattr(info, 'data') else {}
        return PostgresDsn.build(
            scheme="postgresql+asyncpg",
            username=values.get("POSTGRES_USER"),
            password=values.get("POSTGRES_PASSWORD"),
            host=values.get("POSTGRES_SERVER"),
            port=int(values.get("POSTGRES_PORT", 5432)),
            path=values.get("POSTGRES_DB") or "",
        )

    # Redis (for caching)
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Email settings
    SMTP_TLS: bool = True
    SMTP_PORT: Optional[int] = None
    SMTP_HOST: Optional[str] = None
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    EMAILS_FROM_EMAIL: Optional[str] = None
    EMAILS_FROM_NAME: Optional[str] = None

    # Pagination
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100

    model_config = {
        "env_file": ".env",
        "case_sensitive": True,
        "extra": "ignore",
        "env_parse_none_str": "None"
    }


settings = Settings()