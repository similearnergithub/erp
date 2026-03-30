from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "ERP PO Management"
    app_env: str = "dev"
    secret_key: str = "replace-with-a-secure-random-secret"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 120

    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/erp_po_db"

    github_client_id: str = ""
    github_client_secret: str = ""
    oauth_redirect_uri: str = "http://127.0.0.1:8000/auth/callback"


settings = Settings()
