import numpy as np
from typing import Optional, Tuple

from backend.app.ai_models.face_model import face_model
from backend.app.services.embedding_service import serialize_embedding, deserialize_embedding
from backend.app.core.logger import logger


class FaceService:

    def generate_embedding(self, image: np.ndarray) -> Optional[str]:
        embedding = face_model.generate_embedding(image)
        if embedding is None:
            return None
        return serialize_embedding(embedding)

    def verify(self, image: np.ndarray, stored_embedding_str: str) -> Tuple[bool, float]:
        stored = deserialize_embedding(stored_embedding_str)
        if stored is None:
            logger.error("FaceService: invalid stored embedding")
            return False, 0.0
        is_match, confidence = face_model.predict(image, stored)
        return is_match, confidence


face_service = FaceService()
