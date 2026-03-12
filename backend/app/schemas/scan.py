from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class ScanRequest(BaseModel):
    title: str = Field(min_length=3, max_length=120)
    text: str = Field(min_length=50, max_length=50000)


class AISignal(BaseModel):
    name: str
    score: float
    weight: float
    detail: str


class SourceMatch(BaseModel):
    sentence: str
    source_url: str
    similarity: float
    match_type: str
    source_text: str
    source_kind: str = "reference"
    source_title: str = ""
    retrieval_method: str = "seed_corpus"


class ScanResponse(BaseModel):
    document_id: str
    title: str
    word_count: int
    ai_score: float
    plagiarism_score: float
    ai_band: str
    ai_signals: List[AISignal]
    matched_sources: List[SourceMatch]
    summary: str


class ScanHistoryItem(BaseModel):
    document_id: str
    title: str
    word_count: int
    ai_score: float
    plagiarism_score: float
    created_at: str


class ScanJobResponse(BaseModel):
    job_id: str
    status: str
    document_id: Optional[str] = None
    message: str
