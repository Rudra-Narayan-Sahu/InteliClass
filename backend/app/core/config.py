from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    APP_NAME: str = "AI Attendance System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    DATABASE_URL: str = "sqlite:///./database.db"

    JWT_SECRET_KEY: str = "change-this-secret-key-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    SUPABASE_URL: Optional[str] = None
    SUPABASE_KEY: Optional[str] = None

    UPLOAD_IMAGE_DIR: str = "uploads/images"
    UPLOAD_AUDIO_DIR: str = "uploads/audio"
    EMBEDDING_FACE_DIR: str = "embeddings/face"
    EMBEDDING_VOICE_DIR: str = "embeddings/voice"

    FACE_SIMILARITY_THRESHOLD: float = 0.5
    VOICE_SIMILARITY_THRESHOLD: float = 0.5
    FUSION_WEIGHT_FACE: float = 0.5
    FUSION_WEIGHT_VOICE: float = 0.5

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
