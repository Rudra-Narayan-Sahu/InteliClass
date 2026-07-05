import numpy as np
import cv2
from typing import List, Optional, Tuple

from backend.app.core.config import settings
from backend.app.core.logger import logger


class FaceModel:

    def __init__(self):
        self._detector = None
        self._encoder = None
        self._predictor = None
        self._input_size = (160, 160)

    def _lazy_init(self):
        if self._detector is not None:
            return
        try:
            import dlib
            self._detector = dlib.get_frontal_face_detector()
            self._predictor = dlib.shape_predictor(self._get_model_path("shape_predictor_68_face_landmarks.dat"))
            self._encoder = dlib.face_recognition_model_v1(self._get_model_path("dlib_face_recognition_resnet_model_v1.dat"))
            logger.info("FaceModel: dlib backend initialized")
        except Exception:
            logger.warning("FaceModel: dlib not available, falling back to face_recognition")
            import face_recognition
            self._detector = "face_recognition"
            self._encoder = "face_recognition"

    def _get_model_path(self, filename: str) -> str:
        import os
        import face_recognition_models
        base = os.path.dirname(face_recognition_models.__file__)
        return os.path.join(base, "models", filename)

    def detect_faces(self, image: np.ndarray) -> List[Tuple[int, int, int, int]]:
        self._lazy_init()
        if self._detector == "face_recognition":
            import face_recognition
            boxes = face_recognition.face_locations(image, model="hog")
            return [(t, r, b, l) for (t, r, b, l) in boxes]
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
        faces = self._detector(gray, 1)
        return [(f.top(), f.right(), f.bottom(), f.left()) for f in faces]

    def generate_embedding(self, image: np.ndarray) -> Optional[np.ndarray]:
        self._lazy_init()
        faces = self.detect_faces(image)
        if not faces:
            logger.warning("FaceModel: no face detected")
            return None

        if self._detector == "face_recognition":
            import face_recognition
            encodings = face_recognition.face_encodings(image, known_face_locations=faces)
            return encodings[0] if encodings else None

        import dlib
        top, right, bottom, left = faces[0]
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
        rect = dlib.rectangle(left, top, right, bottom)
        shape = self._predictor(gray, rect)
        embedding = np.array(self._encoder.compute_face_descriptor(image, shape))
        return embedding

    def compare_embeddings(self, emb1: np.ndarray, emb2: np.ndarray) -> float:
        distance = np.linalg.norm(emb1 - emb2)
        similarity = float(1.0 - distance / 2.0)
        return max(0.0, min(1.0, similarity))

    def predict(self, image: np.ndarray, stored_embedding: np.ndarray) -> Tuple[bool, float]:
        embedding = self.generate_embedding(image)
        if embedding is None:
            return False, 0.0
        similarity = self.compare_embeddings(embedding, stored_embedding)
        is_match = similarity >= settings.FACE_SIMILARITY_THRESHOLD
        return is_match, similarity


face_model = FaceModel()
