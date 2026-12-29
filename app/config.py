
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Database
    DB_URL: str

    # JWT authentication
    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # Local inference service
    INFERENCE_SERVICE_URL: str = "http://127.0.0.1:9000"
    INFERENCE_SERVICE_TOKEN: str

    # Ollama settings (used by local inference service)
    OLLAMA_BASE_URL: str = "http://127.0.0.1:11434"
    OLLAMA_MODEL: str = "qwen2.5:3b-instruct"

    # Embedding model
    BGE_MODEL: str = "BAAI/bge-small-en-v1.5"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

    @property
    def database_url(self):
        return self.DB_URL


settings = Settings()
