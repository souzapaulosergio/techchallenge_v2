from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import Field
import os

# raiz do projeto
BASE_DIR = Path(__file__).resolve().parent.parent.parent

CORE_DIR = BASE_DIR / "app" / "core"


class Settings(BaseSettings):
    data_dir: Path = CORE_DIR

    database_url: str = Field(
        default_factory=lambda:
        f"sqlite:///{(CORE_DIR / 'b3.db').as_posix()}"
    )

    log_level: str = "INFO"

    jwt_secret_key: str = os.getenv("JWT_SECRET_KEY")
    jwt_algorithm: str = os.getenv("JWT_ALGORITHM")
    jwt_access_token_expire_minutes: int = 60

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()

print(settings.database_url)