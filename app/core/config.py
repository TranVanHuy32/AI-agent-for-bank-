# app/core/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    GOOGLE_API_KEY: str
    VECTOR_DB_PATH: str = "vector_db_faiss"
    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()