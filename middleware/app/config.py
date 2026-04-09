from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    mirofish_api_url: str = "http://localhost:5001"
    database_url: str = "sqlite+aiosqlite:///./data/market_analyzer.db"
    middleware_secret_key: str = "dev-secret-change-me"

    # LLM config (used by middleware for sentiment classification)
    llm_api_key: str = ""
    llm_base_url: str = "https://api.openai.com/v1"
    llm_model_name: str = "gpt-4o-mini"

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
