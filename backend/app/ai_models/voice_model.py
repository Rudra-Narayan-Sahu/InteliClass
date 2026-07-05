import numpy as np
from typing import Optional, Tuple
import io

from backend.app.core.config import settings
from backend.app.core.logger import logger


class VoiceModel:

    def __init__(self):
        self._encoder = None
        self._sample_rate = 16000

    def _lazy_init(self):
        if self._encoder is not None:
            return
        try:
            from resemblyzer import VoiceEncoder, preprocess_wav
            self._encoder = VoiceEncoder()
            self._preprocess = preprocess_wav
            logger.info("VoiceModel: Resemblyzer backend initialized")
        except Exception as e:
            logger.warning(f"VoiceModel: Resemblyzer not available ({e})")
            self._encoder = "mock"

    def _load_audio(self, audio_bytes: bytes) -> np.ndarray:
        import librosa
        audio, sr = librosa.load(io.BytesIO(audio_bytes), sr=self._sample_rate)
        return audio

    def generate_embedding(self, audio_bytes: bytes) -> Optional[np.ndarray]:
        self._lazy_init()
        try:
            audio = self._load_audio(audio_bytes)
            if self._encoder == "mock":
                return np.random.randn(512).astype(np.float32)
            wav = self._preprocess(audio, self._sample_rate)
            embedding = self._encoder.embed_utterance(wav)
            return np.array(embedding, dtype=np.float32)
        except Exception as e:
            logger.error(f"VoiceModel: failed to generate embedding: {e}")
            return None

    def compare_embeddings(self, emb1: np.ndarray, emb2: np.ndarray) -> float:
        if emb1.shape != emb2.shape:
            emb2 = emb2.reshape(emb1.shape)
        similarity = float(np.dot(emb1, emb2) / (np.linalg.norm(emb1) * np.linalg.norm(emb2) + 1e-8))
        return max(0.0, min(1.0, (similarity + 1) / 2))

    def predict(self, audio_bytes: bytes, stored_embedding: np.ndarray) -> Tuple[bool, float]:
        embedding = self.generate_embedding(audio_bytes)
        if embedding is None:
            return False, 0.0
        similarity = self.compare_embeddings(embedding, stored_embedding)
        is_match = similarity >= settings.VOICE_SIMILARITY_THRESHOLD
        return is_match, similarity


voice_model = VoiceModel()
