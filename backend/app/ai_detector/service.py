from __future__ import annotations

import math
import re
from collections import Counter
from typing import List, Tuple

from app.ai_detector.provider import get_ai_classifier_provider
from app.schemas.scan import AISignal


class AIDetectorService:
    def __init__(self) -> None:
        self.classifier_provider = get_ai_classifier_provider()

    def score_text(self, text: str) -> Tuple[float, str, List[AISignal]]:
        normalized = self._normalize(text)
        tokens = normalized.split()

        signals = self._build_signals(text, tokens)

        weighted_score = sum(signal.score * signal.weight for signal in signals)
        total_weight = sum(signal.weight for signal in signals) or 1.0
        final_score = round(min(0.99, max(0.01, weighted_score / total_weight)), 2)
        if self.classifier_provider.is_fallback:
            final_score = round(min(0.9, max(0.1, final_score * 0.92 + 0.03)), 2)
        else:
            classifier_score = signals[0].score
            final_score = self._calibrate_transformer_score(classifier_score, final_score)
        return final_score, self._band_for_score(final_score), signals

    def _build_signals(self, text: str, tokens: List[str]) -> List[AISignal]:
        classifier_signal = self._classifier_signal(text)
        perplexity_signal = self._perplexity_proxy_signal(tokens)
        burstiness_signal = self._burstiness_signal(text)
        repetition_signal = self._repetition_signal(tokens)

        if self.classifier_provider.is_fallback:
            return [
                classifier_signal,
                perplexity_signal,
                burstiness_signal,
                repetition_signal,
            ]

        classifier_signal.weight = 0.65
        perplexity_signal.weight = 0.15
        burstiness_signal.weight = 0.10
        repetition_signal.weight = 0.10
        perplexity_signal.detail = (
            "Secondary fluency signal. Used as a light calibration feature when the transformer "
            "classifier is active."
        )
        burstiness_signal.detail = (
            "Secondary structure signal. Lower impact when the transformer classifier is active."
        )
        repetition_signal.detail = (
            "Secondary repetition signal. Used only as a weak calibration feature with the transformer classifier."
        )
        return [
            classifier_signal,
            perplexity_signal,
            burstiness_signal,
            repetition_signal,
        ]

    def _classifier_signal(self, text: str) -> AISignal:
        score = self.classifier_provider.score(text)
        if self.classifier_provider.is_fallback:
            detail = (
                "Estimated classifier score from lexical heuristics. Install a transformer "
                "model provider for stronger AI-detection accuracy."
            )
            weight = 0.25
        else:
            detail = (
                "Primary classifier score from the configured transformer provider."
            )
            weight = 0.4
        return AISignal(
            name="classifier",
            score=score,
            weight=weight,
            detail=detail,
        )

    def _perplexity_proxy_signal(self, tokens: List[str]) -> AISignal:
        if len(tokens) < 10:
            score = 0.48
        else:
            token_counts = Counter(tokens)
            probabilities = [token_counts[token] / len(tokens) for token in tokens]
            entropy = -sum(probability * math.log(probability, 2) for probability in probabilities) / len(tokens)
            score = 0.78 - min(entropy / 8, 0.5)

        score = round(min(0.95, max(0.05, score)), 2)
        return AISignal(
            name="perplexity_proxy",
            score=score,
            weight=0.25,
            detail="Uses token entropy as a stand-in for perplexity. Lower entropy tends to push AI risk upward.",
        )

    def _burstiness_signal(self, text: str) -> AISignal:
        sentences = self._sentence_split(text)
        lengths = [len(sentence.split()) for sentence in sentences if sentence.strip()]
        if len(lengths) < 2:
            variance = 0.0
        else:
            mean = sum(lengths) / len(lengths)
            variance = sum((length - mean) ** 2 for length in lengths) / len(lengths)

        normalized_variance = min(variance / 60, 1.0)
        score = round(0.82 - normalized_variance * 0.45, 2)
        score = min(0.95, max(0.05, score))
        return AISignal(
            name="burstiness",
            score=score,
            weight=0.2,
            detail="Measures sentence-length variation. More uniform sentence lengths increase AI risk.",
        )

    def _repetition_signal(self, tokens: List[str]) -> AISignal:
        if not tokens:
            repetition_ratio = 0.0
        else:
            repeated = sum(count for _, count in Counter(tokens).items() if count > 2)
            repetition_ratio = repeated / len(tokens)

        score = round(min(0.92, 0.32 + repetition_ratio * 1.2), 2)
        return AISignal(
            name="repetition",
            score=score,
            weight=0.15,
            detail="Tracks repeated vocabulary and phrasing patterns often seen in generated drafts.",
        )

    def _normalize(self, text: str) -> str:
        return re.sub(r"[^a-z0-9\s]", " ", text.lower())

    def _sentence_split(self, text: str) -> List[str]:
        return [sentence.strip() for sentence in re.split(r"[.!?]+", text) if sentence.strip()]

    def _band_for_score(self, score: float) -> str:
        if score < 0.35:
            return "low"
        if score < 0.75:
            return "moderate"
        return "high"

    def _calibrate_transformer_score(self, classifier_score: float, ensemble_score: float) -> float:
        calibrated = classifier_score * 0.72 + ensemble_score * 0.28
        if classifier_score < 0.45:
            calibrated -= 0.10
        elif classifier_score < 0.60:
            calibrated -= 0.05
        elif classifier_score > 0.85:
            calibrated += 0.04

        return round(min(0.99, max(0.01, calibrated)), 2)
