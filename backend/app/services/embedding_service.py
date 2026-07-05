import json
import numpy as np
from typing import Optional


def serialize_embedding(embedding: np.ndarray) -> str:
    return json.dumps(embedding.tolist())


def deserialize_embedding(embedding_str: Optional[str]) -> Optional[np.ndarray]:
    if not embedding_str:
        return None
    try:
        return np.array(json.loads(embedding_str), dtype=np.float32)
    except (json.JSONDecodeError, TypeError, ValueError):
        return None
