from pydantic_settings import BaseSettings, SettingsConfigDict, model_validator

class Settings(BaseSettings):
    app_env: str = "development"
    database_url: str = "sqlite:///./physicslab.db"
    secret_key: str = "development-only-change-me"
    access_token_minutes: int = 20
    refresh_token_days: int = 14
    cors_origins: str = "http://localhost:5173"
    bootstrap_admin_email: str = ""
    bootstrap_admin_password: str = ""
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @model_validator(mode="after")
    def validate_production_secrets(self):
        if self.app_env == "production" and (self.secret_key == "development-only-change-me" or len(self.secret_key) < 32):
            raise ValueError("Production SECRET_KEY must be a unique random value of at least 32 characters")
        return self

settings = Settings()
