from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Textbook AI Tutor"
    app_env: str = "dev"
    api_prefix: str = "/api/v1"

    # LLM / embedding settings (fill in .env)
    llm_provider: str = "zhipu"
    model_name: str = "glm-4"
    llm_temperature: float = 0.2
    embedding_model: str = "text-embedding-3-small"
    embedding_local_model_dir: str = "../bge-small-zh-v1.5"
    zhipu_api_key: str = ""
    zhipu_base_url: str = "https://open.bigmodel.cn/api/paas/v4"
    openai_api_key: str = ""
    openai_base_url: str = ""

    # Upload limits
    max_upload_mb: int = 50
    upload_chunk_size: int = 1024 * 1024

    # Project paths
    data_dir: Path = Path("data")
    upload_dir: Path = Path("data/uploads")
    parsed_dir: Path = Path("data/parsed")
    vectorstore_dir: Path = Path("data/vectorstore")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        protected_namespaces=(),
    )


settings = Settings()
