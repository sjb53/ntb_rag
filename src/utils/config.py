"""
Configuration management for Nepal Tourism RAG Guide
"""
import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import validator
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    """Application settings"""
    
    # API Keys
    OPENAI_API_KEY: str
    PINECONE_API_KEY: Optional[str] = None
    COHERE_API_KEY: Optional[str] = None
    
    # Database
    CHROMA_PERSIST_DIR: str = "./data/chroma_db"
    DATABASE_URL: str = "sqlite:///data/tourism.db"
    
    # Application
    LOG_LEVEL: str = "INFO"
    DEBUG: bool = False
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # External APIs
    WEATHER_API_KEY: Optional[str] = None
    MAPS_API_KEY: Optional[str] = None
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    JWT_SECRET: str = "your-jwt-secret-change-in-production"
    
    # Rate limiting
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_PERIOD: int = 60  # seconds
    
    # Scraping
    SCRAPE_INTERVAL_HOURS: int = 24
    MAX_CONCURRENT_REQUESTS: int = 5
    
    # Model settings
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    
    # Frontend
    STREAMLIT_SERVER_PORT: int = 8501
    
    class Config:
        env_file = ".env"
        case_sensitive = True
    
    @validator("DATABASE_URL")
    def validate_database_url(cls, v):
        """Validate database URL"""
        if v.startswith("sqlite"):
            # Ensure directory exists for SQLite
            db_path = v.replace("sqlite:///", "")
            os.makedirs(os.path.dirname(db_path), exist_ok=True)
        return v
    
    @validator("CHROMA_PERSIST_DIR")
    def validate_chroma_dir(cls, v):
        """Ensure ChromaDB directory exists"""
        os.makedirs(v, exist_ok=True)
        return v

# Global settings instance
settings = Settings()