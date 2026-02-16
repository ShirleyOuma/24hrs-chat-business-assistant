import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict


load_dotenv(".env.dev")

# -------------------------
# Fetch DB vars
# Database configuration
# -------------------------
ENV = os.getenv("ENV")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")


JWT_SECRET: str = ""
JWT_ALGORITHM: str = ""

REDIS_CONN: dict = {}

if ENV == "dev":
    REDIS_CONN = {
        "REDIS_HOST": os.getenv("REDIS_HOST", "127.0.0.1"),
        "REDIS_PORT": int(os.getenv("REDIS_PORT", 6379)),
        "REDIS_PASSWORD": os.getenv("REDIS_PASSWORD") or None,
    }
    
    JWT_SECRET: str = "CHANGE_ME"
    JWT_ALGORITHM: str = "HS256"

else:
    REDIS_CONN = {
        "REDIS_HOST": os.getenv("REDIS_HOST", "127.0.0.1"),
        "REDIS_PORT": int(os.getenv("REDIS_PORT", 6379)),
        "REDIS_PASSWORD": os.getenv("REDIS_PASSWORD") or None,
    }

    JWT_SECRET = os.getenv("JWT_SECRET")
    JWT_ALGORITHM = os.getenv("JWT_ALGORITHM")



class Settings(BaseSettings):
        
    # App
    APP_NAME: str = "AI Chatbot"
    DEBUG: bool = True

    # Database
    DATABASE_URL: str = f"postgresql+asyncpg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    REDIS_CONN: dict = REDIS_CONN
    HEARTBEAT_TTL: int = 30

    # Auth / JWT
    JWT_SECRET: str = "CHANGE_ME"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_TTL: int = 15  # minutes
    REFRESH_TOKEN_TTL: int = 60 * 24 * 30  # 30 days in minutes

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
    BUSINESS_JSON_PATH: str = "knowledge/business_data.json"
    VECTOR_STORE_PATH: str = "knowledge/embeddings/vector_store"

    
    # -------------------------
    # LLM Ollama
    # -------------------------
    OLLAMA_EMBED_MODEL: str = "nomic-embed-text"
    OLLAMA_URL: str = "http://127.0.0.1:11434"  # ✅ FIXED

    # ---------------------------
    # Pydantic v2 config
    # ---------------------------
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",  # ignore unknown env vars
    )


# -------------------------
# Create global settings instance
# -------------------------
settings = Settings()
