from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings and configuration."""
    
    # Environment
    environment: str = "development"
    debug: bool = False
    
    # Redis Configuration
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    redis_password: Optional[str] = None
    
    # MongoDB Configuration
    mongo_host: str = "localhost"
    mongo_port: int = 27017
    mongo_database: str = "game_leaderboard"
    mongo_user: Optional[str] = None
    mongo_password: Optional[str] = None
    
    # Celery Configuration
    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/0"
    celery_worker_concurrency: int = 4
    celery_max_tasks_per_child: int = 1000
    celery_task_time_limit: int = 30 * 60  # 30 minutes
    celery_task_soft_time_limit: int = 25 * 60  # 25 minutes
    
    # Application Configuration
    app_name: str = "Game Leaderboard API"
    app_version: str = "1.0.0"
    host: str = "0.0.0.0"
    port: int = 8000
    
    # Leaderboard Configuration
    leaderboard_key: str = "game_leaderboard"
    max_leaderboard_size: int = 100
    
    # Security Configuration
    cors_origins: list = ["*"]
    cors_allow_credentials: bool = True
    
    # Logging Configuration
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        env_prefix = ""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        # Override debug based on environment
        if self.environment == "production":
            self.debug = False
            self.log_level = "WARNING"
        
        # Build Redis URL with password if provided
        if self.redis_password:
            self.celery_broker_url = f"redis://:{self.redis_password}@{self.redis_host}:{self.redis_port}/{self.redis_db}"
            self.celery_result_backend = f"redis://:{self.redis_password}@{self.redis_host}:{self.redis_port}/{self.redis_db}"
        else:
            self.celery_broker_url = f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"
            self.celery_result_backend = f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"
        
        # Build MongoDB URL with credentials if provided
        if self.mongo_user and self.mongo_password:
            self.mongo_url = f"mongodb://{self.mongo_user}:{self.mongo_password}@{self.mongo_host}:{self.mongo_port}/{self.mongo_database}"
        else:
            self.mongo_url = f"mongodb://{self.mongo_host}:{self.mongo_port}/{self.mongo_database}"


settings = Settings()
