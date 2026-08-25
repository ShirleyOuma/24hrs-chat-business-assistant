import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings
from typing import Optional


load_dotenv()


class Settings(BaseSettings):
        
    # App
    APP_NAME: str = "AI Chatbot"
    DEBUG: bool = True
    ENV: str = "dev"
    
    # -------------------Database Configuration-------------------
    
    DB_USER: str
    DB_PASSWORD: str
    DB_HOST: str
    DB_PORT: str
    DB_NAME: str

    # Database
    @property
    def DATABASE_URL(self) -> str:
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    # Auth / JWT
    JWT_SECRET: str 
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_TTL: int = 15 
    REFRESH_TOKEN_TTL: int = 60 * 24 * 30     

    # -------------------------
    # Languages
    # -------------------------
    LANGUAGE_MAP: dict = {"1": "en", "2": "sw", "3": "fr", "4": "ar"}
    LANGUAGE_MENU: str = "1️⃣ English 2️⃣ Swahili 3️⃣ French 4️⃣ Arabic"

    # -------------------------
    # Intent
    # -------------------------
    INTENT_TIMEOUT: float = 300
    CONFIDENCE_THRESHOLD: float = 0.35
    
    # -------------------------
    # Knowledge base 
    # -------------------------
    BUSINESS_JSON_PATH: str 
    VECTOR_STORE_PATH: str 

    
    # -------------------------
    # LLM Ollama
    # -------------------------
    USE_LLM: bool = True
    LLM_PROVIDER: str 
    HF_API_TOKEN: Optional[str] = None
    HF_MODEL_NAME: str = "mistralai/Mistral-7B-Instruct-v0.2"
    HF_EMBED_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # OLLAMA_EMBED_MODEL: str = "nomic-embed-text"
    # OLLAMA_URL: str
    # OLLAMA_IP: str = "localhost"
    # OLLAMA_PORT: int = 11434
    # MODEL_NAME: str
    # MODEL_MM_NAME: Optional[str] = None
    
    
    REDIS_URL: str = "redis://localhost:6379"
    redis_host: str = "localhost"
    redis_port: int = 6379
    heartbeat_ttl: int = 60


    class Config:
        env_file = ".env"
        case_sensitive = False
        env_file_encoding = 'utf-8'

# -------------------------
# Create global settings instance
# -------------------------
settings = Settings()
