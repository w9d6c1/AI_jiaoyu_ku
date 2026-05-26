from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "EduMind"
    app_debug: bool = True
    app_secret_key: str = "change-me-to-a-random-secret"
    database_url: str = "sqlite+aiosqlite:///./edumind.db"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    llm_api_key: str = ""
    llm_model: str = "deepseek-chat"
    llm_base_url: str = "https://api.deepseek.com"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
