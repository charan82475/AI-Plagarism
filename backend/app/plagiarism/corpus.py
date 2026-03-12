from __future__ import annotations

from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class CorpusEntry:
    source_url: str
    text: str


SEED_CORPUS: List[CorpusEntry] = [
    CorpusEntry(
        source_url="https://en.wikipedia.org/wiki/Artificial_intelligence",
        text="Artificial intelligence is intelligence demonstrated by machines, in contrast to the natural intelligence displayed by humans and animals.",
    ),
    CorpusEntry(
        source_url="internal://reference-corpus/education-ai",
        text="Artificial intelligence tools are changing education by helping teachers review work faster and giving students new ways to learn.",
    ),
    CorpusEntry(
        source_url="internal://reference-corpus/academic-integrity",
        text="Teachers need practical workflows for detecting copied content, paraphrased plagiarism, and collaboration between students.",
    ),
]
