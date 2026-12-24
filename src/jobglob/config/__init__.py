from pathlib import Path

from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

# loads values from .env into environment
load_dotenv(override=True)


class Config(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="JOBGLOB_")
    log_level: str
    sqlite_db_path: Path
    database_type: str


config: Config = Config.settings_cached()
