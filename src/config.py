import os
from typing import Optional
from pydantic import ConfigDict
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application configuration"""
    
    model_config = ConfigDict(env_file=".env", case_sensitive=True)
    
    # App settings
    APP_NAME: str = "observability-demo"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False
    
    # Server config
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Prometheus
    PROMETHEUS_PORT: int = 8000
    METRICS_PATH: str = "/metrics"
    
    # Jaeger/Tracing
    JAEGER_AGENT_HOST: str = "localhost"
    JAEGER_AGENT_PORT: int = 6831
    ENABLE_TRACING: bool = True
    
    # Anomaly Detection
    ANOMALY_CHECK_INTERVAL: int = 60  # seconds
    ANOMALY_THRESHOLD: float = 0.7
    TRAINING_WINDOW_HOURS: int = 24
    MODEL_UPDATE_INTERVAL: int = 3600  # 1 hour
    
    # Metrics collection
    COLLECT_SYSTEM_METRICS: bool = True
    METRIC_COLLECTION_INTERVAL: int = 10


# global settings instance
settings = Settings()
