from __future__ import annotations

from app.plagiarism.service import PlagiarismService
from app.plagiarism.web_sources import WebCandidate


def test_seed_corpus_fallback_returns_reference_match() -> None:
    service = PlagiarismService()
    match = service._best_seed_corpus_match(
        "Artificial intelligence is intelligence demonstrated by machines, in contrast to the natural intelligence displayed by humans and animals."
    )

    assert match is not None
    assert match.source_kind == "reference"
    assert match.retrieval_method == "seed_corpus_external"
    assert match.source_url == "https://en.wikipedia.org/wiki/Artificial_intelligence"


def test_live_web_match_is_preferred_when_available() -> None:
    service = PlagiarismService()
    sentence = "Teachers need practical workflows for detecting copied content, paraphrased plagiarism, and collaboration between students."

    service.web_source_service.search = lambda _: [
        WebCandidate(
            url="https://example.org/article",
            title="Academic Integrity Article",
            snippet="Teachers need practical workflows for detecting copied content.",
            content=sentence,
        )
    ]

    match = service._best_live_web_match(sentence)

    assert match is not None
    assert match.source_kind == "web"
    assert match.source_url == "https://example.org/article"


def test_seed_corpus_fallback_rejects_unrelated_agriculture_text() -> None:
    service = PlagiarismService()
    match = service._best_seed_corpus_match(
        "A CNN combined with VGG16 detects diseases from crop leaf images, while temperature, humidity, soil moisture, light intensity, and NPK nutrient values are analysed using LSTM and XGBoost to estimate disease risk."
    )

    assert match is None


def test_seed_corpus_fallback_excludes_ai_domains() -> None:
    service = PlagiarismService()
    assert service._is_excluded_domain("https://openai.com/research/")
    assert not service._is_excluded_domain("https://en.wikipedia.org/wiki/Artificial_intelligence")
