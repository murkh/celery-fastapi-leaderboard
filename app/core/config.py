from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings and configuration."""
    
    # Redis Configuration
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    redis_password: Optional[str] = None
    
    # Celery Configuration
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/0"
    
    # Application Configuration
    app_name: str = "Game Leaderboard API"
    app_version: str = "1.0.0"
    debug: bool = True
    
    # Leaderboard Configuration
    leaderboard_key: str = "game_leaderboard"
    max_leaderboard_size: int = 100
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
