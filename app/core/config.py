# app/core/config.py
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    OLLAMA_MODEL: str = "qwen2:7b-instruct"
    LOCAL_VECTOR_DB_PATH: str = "./chroma_db_local"
    LOCAL_COLLECTION_NAME: str = "banking_documents"
    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()