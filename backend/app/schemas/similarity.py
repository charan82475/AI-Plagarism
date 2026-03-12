from __future__ import annotations

from pydantic import BaseModel


class SimilarDocument(BaseModel):
    document_id: str
    title: str
    similarity: float
    matched_sentence: str
    created_at: str
