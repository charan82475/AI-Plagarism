from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

from app.ai_detector.service import AIDetectorService  # noqa: E402
from app.embeddings.service import get_embedding_service  # noqa: E402
from app.plagiarism.service import PlagiarismService  # noqa: E402


CASES = [
    {
        "name": "wiki_exact_copy",
        "kind": "plagiarism",
        "text": (
            "Artificial intelligence is intelligence demonstrated by machines, "
            "in contrast to the natural intelligence displayed by humans and animals."
        ),
    },
    {
        "name": "agriculture_original",
        "kind": "plagiarism",
        "text": (
            "A CNN combined with VGG16 detects diseases from crop leaf images, while "
            "temperature, humidity, soil moisture, light intensity, and NPK nutrient "
            "values are analysed using LSTM and XGBoost to estimate disease risk."
        ),
    },
    {
        "name": "human_style_paragraph",
        "kind": "ai",
        "text": (
            "I drafted the report after speaking with two teachers and a student advisor. "
            "Most of the concerns were practical: turnaround time, false accusations, and "
            "whether a detector would actually help them make better decisions."
        ),
    },
    {
        "name": "ai_style_paragraph",
        "kind": "ai",
        "text": (
            "Artificial intelligence is rapidly transforming educational workflows by "
            "enabling scalable review, automated analysis, and more efficient decision-making "
            "across academic environments."
        ),
    },
]


def main() -> int:
    ai_service = AIDetectorService()
    plagiarism_service = PlagiarismService()
    embedding_service = get_embedding_service()

    output = {
        "ai_classifier_provider": ai_service.classifier_provider.provider_name,
        "embedding_provider": embedding_service.provider.provider_name,
        "cases": [],
    }

    for case in CASES:
        entry = {"name": case["name"], "kind": case["kind"]}
        text = case["text"]

        if case["kind"] == "ai":
            score, band, signals = ai_service.score_text(text)
            entry["ai_score"] = score
            entry["ai_band"] = band
            entry["signals"] = [
                {"name": signal.name, "score": signal.score}
                for signal in signals
            ]
        else:
            sentences = embedding_service.chunk_sentences(text)
            score, matches = plagiarism_service.score_sentences(sentences)
            entry["plagiarism_score"] = score
            entry["matches"] = [
                {
                    "source_url": match.source_url,
                    "similarity": match.similarity,
                    "match_type": match.match_type,
                    "source_kind": match.source_kind,
                }
                for match in matches
            ]

        output["cases"].append(entry)

    print(json.dumps(output, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
