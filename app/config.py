from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    openai_api_key: str
    embedding_model: str = "text-embedding-3-small"
    llm_model: str = "gpt-4"
    chunk_size: int = 1000
    chunk_overlap: int = 200
    top_k_results: int = 3

    docs_path: str = "data/documents"
    vectorstore_path: str = "data/vectorstore"

    class Config:
        env_file = ".env"

@lru_cache
def get_settings():
    return Settings()