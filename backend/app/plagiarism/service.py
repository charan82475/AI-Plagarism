from __future__ import annotations

import re
from difflib import SequenceMatcher
from typing import List, Optional, Tuple
from urllib.parse import urlparse

from app.core.config import settings
from app.embeddings.service import get_embedding_service
from app.plagiarism.corpus import SEED_CORPUS
from app.plagiarism.utils import STOPWORDS, normalize_text, tokenize_keywords
from app.plagiarism.web_sources import LiveWebSourceService, WebCandidate
from app.schemas.scan import SourceMatch


class PlagiarismService:
    def __init__(self) -> None:
        self.embedding_service = get_embedding_service()
        self.web_source_service = LiveWebSourceService()
        self.excluded_domains = set(settings.plagiarism_excluded_domains)
        self.corpus_texts = [entry.text for entry in SEED_CORPUS]
        self.corpus_embeddings = self.embedding_service.encode(self.corpus_texts)

    def score_sentences(self, sentences: List[str]) -> Tuple[float, List[SourceMatch]]:
        matches = self.build_matches(sentences)
        if not sentences:
            return 0.0, matches

        exact_like_matches = [match for match in matches if match.source_kind == "web"]
        reference_matches = [match for match in matches if match.source_kind != "web"]

        web_weight = sum(match.similarity for match in exact_like_matches) * 1.15
        reference_weight = sum(match.similarity for match in reference_matches) * 0.55
        score = min(0.98, (web_weight + reference_weight) / max(len(sentences), 1))
        return round(score, 2), matches

    def build_matches(self, sentences: List[str]) -> List[SourceMatch]:
        matches: List[SourceMatch] = []

        for sentence in self._rank_candidate_sentences(sentences):
            live_match = self._best_live_web_match(sentence)
            if live_match:
                matches.append(live_match)
                continue

            if settings.plagiarism_allow_reference_fallback:
                reference_match = self._best_seed_corpus_match(sentence)
                if reference_match:
                    matches.append(reference_match)

        matches.sort(key=lambda item: (item.source_kind != "web", -item.similarity))
        return matches[:5]

    def _rank_candidate_sentences(self, sentences: List[str]) -> List[str]:
        ranked = sorted(
            (
                sentence
                for sentence in sentences
                if len(sentence.split()) >= 6
            ),
            key=self._sentence_priority,
            reverse=True,
        )
        return ranked[:8]

    def _sentence_priority(self, sentence: str) -> float:
        keywords = tokenize_keywords(sentence)
        keyword_count = len(keywords)
        unique_ratio = len(set(keywords)) / max(keyword_count, 1)
        return keyword_count * 0.6 + unique_ratio * 2.0 + min(len(sentence) / 240, 1.0)

    def _best_live_web_match(self, sentence: str) -> Optional[SourceMatch]:
        candidates = self.web_source_service.search(sentence)
        if not candidates:
            return None

        sentence_embedding = self.embedding_service.encode([sentence])[0]
        normalized_sentence = normalize_text(sentence)
        best_match: Optional[SourceMatch] = None

        for candidate in candidates:
            matched_excerpt, score, match_type = self._score_candidate(sentence, normalized_sentence, sentence_embedding, candidate)
            if score < 0.62:
                continue

            current = SourceMatch(
                sentence=sentence,
                source_url=candidate.url,
                similarity=round(min(score, 0.99), 2),
                match_type=match_type,
                source_text=matched_excerpt or candidate.snippet or candidate.title,
                source_kind="web",
                source_title=candidate.title,
                retrieval_method=self.web_source_service.provider,
            )
            if best_match is None or current.similarity > best_match.similarity:
                best_match = current

        return best_match

    def _score_candidate(
        self,
        sentence: str,
        normalized_sentence: str,
        sentence_embedding: List[float],
        candidate: WebCandidate,
    ) -> Tuple[str, float, str]:
        passages = self._extract_candidate_passages(candidate, sentence)
        if not passages:
            passages = [candidate.content]

        passage_embeddings = self.embedding_service.encode(passages)
        best_score = 0.0
        best_passage = ""
        best_type = "related"

        for passage, passage_embedding in zip(passages, passage_embeddings):
            normalized_passage = normalize_text(passage)
            sequence_score = SequenceMatcher(None, normalized_sentence, normalized_passage).ratio()
            lexical_score = self._jaccard_similarity(normalized_sentence, normalized_passage)
            vector_score = self.embedding_service.cosine_similarity(sentence_embedding, passage_embedding)

            query_terms = set(tokenize_keywords(sentence))
            passage_terms = set(tokenize_keywords(passage))
            coverage = len(query_terms & passage_terms) / max(len(query_terms), 1)

            combined_score = (
                vector_score * 0.45
                + sequence_score * 0.30
                + lexical_score * 0.15
                + coverage * 0.10
            )

            if combined_score > best_score:
                best_score = combined_score
                best_passage = passage
                if sequence_score >= 0.84 and coverage >= 0.7:
                    best_type = "exact"
                elif vector_score >= 0.76 and coverage >= 0.45:
                    best_type = "paraphrase"
                else:
                    best_type = "related"

        return best_passage, best_score, best_type

    def _extract_candidate_passages(self, candidate: WebCandidate, sentence: str) -> List[str]:
        passages = []
        query_terms = set(tokenize_keywords(sentence))
        raw_passages = [
            segment.strip()
            for segment in re.split(r"[\n\r]+|(?<=[.!?])\s{2,}", candidate.content)
            if segment.strip()
        ]

        for passage in raw_passages:
            terms = set(tokenize_keywords(passage))
            overlap = len(query_terms & terms)
            if overlap >= max(2, min(5, len(query_terms) // 3)):
                passages.append(passage[:650])
            if len(passages) >= 8:
                break

        return passages

    def _best_seed_corpus_match(self, sentence: str) -> Optional[SourceMatch]:
        normalized_sentence = normalize_text(sentence)
        best_similarity = 0.0
        best_entry_index = -1
        best_type = ""

        for index, entry in enumerate(SEED_CORPUS):
            if not self._is_external_source(entry.source_url):
                continue
            if self._is_excluded_domain(entry.source_url):
                continue

            normalized_source = normalize_text(entry.text)
            sequence_score = SequenceMatcher(None, normalized_sentence, normalized_source).ratio()
            lexical_score = self._jaccard_similarity(normalized_sentence, normalized_source)
            keyword_coverage = self._keyword_coverage(sentence, entry.text)

            semantic_score = max(sequence_score * 0.96, lexical_score * 0.92, keyword_coverage)

            if sequence_score < 0.78 and lexical_score < 0.72 and keyword_coverage < 0.74:
                continue

            if semantic_score > best_similarity:
                best_similarity = semantic_score
                best_entry_index = index
                if sequence_score >= 0.9 and lexical_score >= 0.82:
                    best_type = "exact"
                elif sequence_score >= 0.8 and lexical_score >= 0.72 and keyword_coverage >= 0.74:
                    best_type = "paraphrase"
                else:
                    best_type = "related"

        if best_entry_index < 0 or best_similarity < 0.74:
            return None

        best_entry = SEED_CORPUS[best_entry_index]
        return SourceMatch(
            sentence=sentence,
            source_url=best_entry.source_url,
            similarity=round(min(best_similarity, 0.99), 2),
            match_type=best_type,
            source_text=best_entry.text,
            source_kind="reference",
            source_title="Trusted reference source",
            retrieval_method="seed_corpus_external",
        )

    def _jaccard_similarity(self, left: str, right: str) -> float:
        left_tokens = {token for token in left.split() if token not in STOPWORDS}
        right_tokens = {token for token in right.split() if token not in STOPWORDS}
        if not left_tokens or not right_tokens:
            return 0.0

        intersection = left_tokens & right_tokens
        union = left_tokens | right_tokens
        return len(intersection) / len(union)

    def _keyword_coverage(self, left: str, right: str) -> float:
        left_tokens = set(tokenize_keywords(left))
        right_tokens = set(tokenize_keywords(right))
        if not left_tokens or not right_tokens:
            return 0.0
        return len(left_tokens & right_tokens) / len(left_tokens)

    def _is_external_source(self, source_url: str) -> bool:
        return source_url.startswith("http://") or source_url.startswith("https://")

    def _is_excluded_domain(self, url: str) -> bool:
        hostname = (urlparse(url).hostname or "").lower()
        if not hostname:
            return True
        return any(
            hostname == domain or hostname.endswith(f".{domain}")
            for domain in self.excluded_domains
        )
