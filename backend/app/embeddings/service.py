from __future__ import annotations

import math
import re
from collections import Counter
from functools import lru_cache
from importlib.util import find_spec
from typing import List

import numpy as np

from app.core.config import settings


class EmbeddingSearchService:
    def __init__(self) -> None:
        self.provider = self._build_provider()

    def chunk_sentences(self, text: str) -> List[str]:
        parts = [part.strip() for part in re.split(r"[.!?]+", text.replace("\n", " ")) if part.strip()]
        return [part for part in parts if len(part.split()) >= 5]

    def encode(self, texts: List[str]) -> List[List[float]]:
        return self.provider.encode(texts)

    def cosine_similarity(self, left: List[float], right: List[float]) -> float:
        left_vec = np.array(left, dtype=float)
        right_vec = np.array(right, dtype=float)
        if left_vec.shape != right_vec.shape:
            return 0.0
        left_norm = np.linalg.norm(left_vec)
        right_norm = np.linalg.norm(right_vec)
        if left_norm == 0 or right_norm == 0:
            return 0.0
        return float(np.dot(left_vec, right_vec) / (left_norm * right_norm))

    def _build_provider(self) -> "BaseEmbeddingProvider":
        if settings.embedding_provider in {"auto", "sentence-transformers"}:
            if find_spec("sentence_transformers") is not None:
                provider = SentenceTransformerProvider(settings.embedding_model_name)
                if provider.is_available:
                    return provider
        return FallbackEmbeddingProvider()


class BaseEmbeddingProvider:
    provider_name = "base"
    is_available = True

    def encode(self, texts: List[str]) -> List[List[float]]:
        raise NotImplementedError


class FallbackEmbeddingProvider(BaseEmbeddingProvider):
    provider_name = "fallback"
    is_available = True

    def encode(self, texts: List[str]) -> List[List[float]]:
        return [self._encode_single(text) for text in texts]

    def _encode_single(self, text: str) -> List[float]:
        normalized = re.sub(r"[^a-z0-9\s]", " ", text.lower())
        tokens = [token for token in normalized.split() if token]
        counts = Counter(tokens)
        total = sum(counts.values()) or 1

        features = [
            len(tokens) / 100,
            len(set(tokens)) / total,
            sum(len(token) for token in tokens) / max(len(tokens), 1) / 10,
            counts.get("ai", 0) / total,
            counts.get("education", 0) / total,
            counts.get("students", 0) / total,
            counts.get("teachers", 0) / total,
            counts.get("writing", 0) / total,
        ]

        hashed = [0.0] * 24
        for token, count in counts.items():
            slot = hash(token) % len(hashed)
            hashed[slot] += count / total

        vector = features + hashed
        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        return [value / norm for value in vector]


class SentenceTransformerProvider(BaseEmbeddingProvider):
    provider_name = "sentence-transformers"

    def __init__(self, model_name: str) -> None:
        self.model_name = model_name
        self.is_available = False
        self._model = None

        try:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(
                model_name,
                local_files_only=settings.huggingface_local_files_only,
            )
            self.is_available = True
        except Exception:
            self.is_available = False

    def encode(self, texts: List[str]) -> List[List[float]]:
        if not self.is_available or self._model is None:
            raise RuntimeError("Sentence transformer provider is not available")

        embeddings = self._model.encode(texts, normalize_embeddings=True)
        return embeddings.tolist()


@lru_cache(maxsize=1)
def get_embedding_service() -> EmbeddingSearchService:
    return EmbeddingSearchService()
