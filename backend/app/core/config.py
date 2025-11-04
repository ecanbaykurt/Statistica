from pydantic_settings import BaseSettings
from pydantic import AnyHttpUrl
from typing import List, Optional


class Settings(BaseSettings):
    app_name: str = "Statistica"
    environment: str = "dev"
    secret_key: str = "dev-secret-change"  # override in env
    access_token_expire_minutes: int = 60 * 24

    # Auth
    jwt_algorithm: str = "HS256"

    # Google Cloud
    gcp_project: Optional[str] = None
    gcs_bucket: Optional[str] = None
    bigquery_dataset: Optional[str] = None

    # Gmail
    gmail_user: Optional[str] = None

    # HuggingFace
    hf_token: Optional[str] = None
    hf_sentence_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    # OpenAI or Azure OpenAI
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4o-mini"

    # CORS
    backends_cors_origins: List[AnyHttpUrl] = []

    class Config:
        env_file = ".env"


settings = Settings()
