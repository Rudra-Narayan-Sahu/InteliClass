from typing import Optional, Tuple

from backend.app.ai_models.voice_model import voice_model
from backend.app.services.embedding_service import serialize_embedding, deserialize_embedding
from backend.app.core.logger import logger


class VoiceService:

    def generate_embedding(self, audio_bytes: bytes) -> Optional[str]:
        embedding = voice_model.generate_embedding(audio_bytes)
        if embedding is None:
            return None
        return serialize_embedding(embedding)

    def verify(self, audio_bytes: bytes, stored_embedding_str: str) -> Tuple[bool, float]:
        stored = deserialize_embedding(stored_embedding_str)
        if stored is None:
            logger.error("VoiceService: invalid stored embedding")
            return False, 0.0
        is_match, confidence = voice_model.predict(audio_bytes, stored)
        return is_match, confidence


voice_service = VoiceService()
