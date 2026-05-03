from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    db_url: str = "postgresql+asyncpg://pgfusion_user:pgfusion_password@localhost:5432/pgfusion"
    vector_dimension: int = 3 # Kept at 3 to match the test file
    log_level: str = "INFO"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()
