from __future__ import annotations

import re
from collections import Counter
from functools import lru_cache
from importlib.util import find_spec

from app.core.config import settings


UNTRAINED_BACKBONE_MODELS = {
    "distilroberta-base",
    "roberta-base",
    "roberta-large",
    "distilbert-base-uncased",
    "bert-base-uncased",
    "microsoft/deberta-v3-base",
    "microsoft/deberta-v3-small",
}


class BaseAIClassifierProvider:
    provider_name = "base"
    is_fallback = False
    is_available = True

    def score(self, text: str) -> float:
        raise NotImplementedError


class FallbackAIClassifierProvider(BaseAIClassifierProvider):
    provider_name = "fallback"
    is_fallback = True
    is_available = True

    def score(self, text: str) -> float:
        normalized = re.sub(r"[^a-z0-9\s]", " ", text.lower())
        tokens = [token for token in normalized.split() if token]
        if not tokens:
            return 0.5

        unique_ratio = len(set(tokens)) / len(tokens)
        transition_words = {"however", "moreover", "therefore", "furthermore", "overall"}
        transition_density = sum(1 for token in tokens if token in transition_words) / len(tokens)
        sentence_lengths = [len(sentence.split()) for sentence in re.split(r"[.!?]+", text) if sentence.strip()]
        avg_sentence_length = sum(sentence_lengths) / max(len(sentence_lengths), 1)
        token_counts = Counter(tokens)
        repetition_ratio = sum(count for count in token_counts.values() if count > 2) / len(tokens)

        score = (
            0.42
            + (1 - unique_ratio) * 0.28
            + min(transition_density * 2.4, 0.12)
            + min(avg_sentence_length / 40, 0.1)
            + min(repetition_ratio * 0.4, 0.14)
        )
        return round(min(0.95, max(0.05, score)), 2)


class TransformersAIClassifierProvider(BaseAIClassifierProvider):
    provider_name = "transformers"
    is_fallback = False

    def __init__(self, model_name: str) -> None:
        self.model_name = model_name
        self.is_available = False
        self._pipeline = None

        if self._looks_like_untrained_backbone(model_name):
            return

        try:
            from transformers import AutoModelForSequenceClassification, AutoTokenizer, pipeline

            tokenizer = AutoTokenizer.from_pretrained(
                model_name,
                local_files_only=settings.huggingface_local_files_only,
            )
            model = AutoModelForSequenceClassification.from_pretrained(
                model_name,
                local_files_only=settings.huggingface_local_files_only,
            )

            self._pipeline = pipeline(
                "text-classification",
                model=model,
                tokenizer=tokenizer,
            )
            self.is_available = True
        except Exception:
            self.is_available = False

    def score(self, text: str) -> float:
        if not self.is_available or self._pipeline is None:
            raise RuntimeError("Transformers classifier provider is not available")

        chunks = [text[index:index + 2048] for index in range(0, min(len(text), 6144), 2048)] or [text[:2048]]
        scores = []

        for chunk in chunks:
            result = self._pipeline(chunk, truncation=True)[0]
            label = str(result.get("label", "")).lower()
            raw_score = float(result.get("score", 0.5))
            scores.append(1 - raw_score if any(token in label for token in ("human", "label_0", "non-ai")) else raw_score)

        return round(sum(scores) / max(len(scores), 1), 2)

    def _looks_like_untrained_backbone(self, model_name: str) -> bool:
        return model_name.strip().lower() in UNTRAINED_BACKBONE_MODELS


def build_ai_classifier_provider() -> BaseAIClassifierProvider:
    if settings.ai_classifier_provider in {"auto", "transformers"}:
        if find_spec("transformers") is not None:
            provider = TransformersAIClassifierProvider(settings.ai_classifier_model_name)
            if provider.is_available:
                return provider
    return FallbackAIClassifierProvider()


@lru_cache(maxsize=1)
def get_ai_classifier_provider() -> BaseAIClassifierProvider:
    return build_ai_classifier_provider()
