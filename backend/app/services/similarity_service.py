from __future__ import annotations

import json
from collections import defaultdict
from typing import DefaultDict, List, Tuple

from sqlalchemy.orm import Session

from app.core.config import settings
from app.embeddings.service import get_embedding_service
from app.models.document import Document
from app.models.document_embedding import DocumentEmbedding
from app.models.user import User
from app.schemas.similarity import SimilarDocument


class SimilarityService:
    def __init__(self) -> None:
        self.embedding_service = get_embedding_service()
        self.provider = settings.vector_index_provider

    def find_similar_documents(
        self,
        db: Session,
        user: User,
        document_id: str,
        limit: int = 5,
    ) -> List[SimilarDocument]:
        document = (
            db.query(Document)
            .filter(Document.id == document_id, Document.user_id == user.id)
            .first()
        )
        if not document:
            return []

        query_embeddings = (
            db.query(DocumentEmbedding)
            .filter(DocumentEmbedding.document_id == document.id)
            .all()
        )
        if not query_embeddings:
            return []

        if self.provider == "faiss":
            return self._local_similarity_search(db, user, document_id, query_embeddings, limit)

        return self._local_similarity_search(db, user, document_id, query_embeddings, limit)

    def _local_similarity_search(
        self,
        db: Session,
        user: User,
        document_id: str,
        query_embeddings: List[DocumentEmbedding],
        limit: int,
    ) -> List[SimilarDocument]:
        candidates = (
            db.query(DocumentEmbedding, Document)
            .join(Document, Document.id == DocumentEmbedding.document_id)
            .filter(Document.user_id == user.id, Document.id != document_id)
            .all()
        )
        if not candidates:
            return []

        scores: DefaultDict[str, List[Tuple[float, str, str, str]]] = defaultdict(list)

        query_vectors = [
            (embedding.sentence, json.loads(embedding.embedding_json))
            for embedding in query_embeddings
        ]

        for embedding_row, document in candidates:
            candidate_vector = json.loads(embedding_row.embedding_json)
            best_score = 0.0
            best_sentence = ""

            for sentence, query_vector in query_vectors:
                score = self.embedding_service.cosine_similarity(query_vector, candidate_vector)
                if score > best_score:
                    best_score = score
                    best_sentence = sentence

            if best_score >= 0.55:
                scores[document.id].append(
                    (
                        best_score,
                        best_sentence,
                        document.title,
                        document.created_at.isoformat(),
                    )
                )

        ranked: List[SimilarDocument] = []
        for candidate_document_id, matches in scores.items():
            avg_score = sum(match[0] for match in matches) / len(matches)
            top_match = max(matches, key=lambda item: item[0])
            ranked.append(
                SimilarDocument(
                    document_id=candidate_document_id,
                    title=top_match[2],
                    similarity=round(min(avg_score, 0.99), 2),
                    matched_sentence=top_match[1],
                    created_at=top_match[3],
                )
            )

        ranked.sort(key=lambda item: item.similarity, reverse=True)
        return ranked[:limit]
