from typing import Optional, Tuple
from backend.app.core.config import settings
from backend.app.core.logger import logger


class FusionModel:

    def __init__(self, face_weight: float = None, voice_weight: float = None):
        self.face_weight = face_weight or settings.FUSION_WEIGHT_FACE
        self.voice_weight = voice_weight or settings.FUSION_WEIGHT_VOICE

    def predict(
        self,
        face_similarity: Optional[float],
        voice_similarity: Optional[float],
    ) -> Tuple[bool, float]:
        scores = []
        weights = []

        if face_similarity is not None:
            scores.append(face_similarity)
            weights.append(self.face_weight)

        if voice_similarity is not None:
            scores.append(voice_similarity)
            weights.append(self.voice_weight)

        if not scores:
            logger.warning("FusionModel: no modalities available for prediction")
            return False, 0.0

        total_weight = sum(weights)
        normalized_weights = [w / total_weight for w in weights]
        fused_score = sum(s * w for s, w in zip(scores, normalized_weights))

        threshold = settings.FACE_SIMILARITY_THRESHOLD * self.face_weight + settings.VOICE_SIMILARITY_THRESHOLD * self.voice_weight
        is_match = fused_score >= threshold

        return is_match, fused_score


fusion_model = FusionModel()
