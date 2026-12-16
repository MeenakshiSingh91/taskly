from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = 'mysql+pymysql://taskly_user:Taskly_123@localhost:3306/taskly'

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Taskly"
    app_version: str = "0.0.0"
    debug: bool = False
    api_token: str = "dev-token"
    admin_token: str = "dev-admin-token"

    default_page_size: int = 10
    max_page_size: int = 100


settings = Settings()
