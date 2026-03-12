from __future__ import annotations

import json
from uuid import uuid4
from typing import List

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.billing.plans import get_plan
from app.ai_detector.service import AIDetectorService
from app.embeddings.service import EmbeddingSearchService
from app.models.billing import UsageLedger
from app.models.document import Document
from app.models.document_embedding import DocumentEmbedding
from app.models.scan_job import ScanJob
from app.models.source import Source
from app.models.user import User
from app.plagiarism.service import PlagiarismService
from app.schemas.scan import ScanHistoryItem, ScanJobResponse, ScanRequest, ScanResponse, SourceMatch
from app.utils.summary import build_scan_summary
from app.workers.queue_service import get_queue_service


class ScanService:
    def __init__(self) -> None:
        self.ai_detector = AIDetectorService()
        self.embedding_search = EmbeddingSearchService()
        self.plagiarism = PlagiarismService()
        self.queue_service = get_queue_service()

    def create_scan_job(self, db: Session, user: User, payload: ScanRequest) -> ScanJobResponse:
        job = ScanJob(
            user_id=user.id,
            title=payload.title,
            text=payload.text,
            status="queued",
        )
        db.add(job)
        db.commit()
        db.refresh(job)
        dispatch = self.queue_service.enqueue_scan_job(job.id)

        if dispatch.status == "failed":
            job.status = "queued"
            job.error_message = dispatch.message
            db.commit()

        return ScanJobResponse(
            job_id=job.id,
            status=job.status,
            document_id=job.document_id,
            message=dispatch.message,
        )

    def get_scan_job(self, db: Session, user: User, job_id: str) -> ScanJobResponse:
        job = (
            db.query(ScanJob)
            .filter(ScanJob.id == job_id, ScanJob.user_id == user.id)
            .first()
        )
        if not job:
            raise HTTPException(status_code=404, detail="Scan job not found")

        message = "Scan job completed." if job.status == "completed" else "Scan job pending."
        if job.status == "failed" and job.error_message:
            message = job.error_message

        return ScanJobResponse(
            job_id=job.id,
            status=job.status,
            document_id=job.document_id,
            message=message,
        )

    def process_scan_job(self, db: Session, user: User, job_id: str) -> ScanResponse:
        job = (
            db.query(ScanJob)
            .filter(ScanJob.id == job_id, ScanJob.user_id == user.id)
            .first()
        )
        if not job:
            raise HTTPException(status_code=404, detail="Scan job not found")

        if job.status == "completed" and job.document_id:
            return self._load_completed_response(db, user, job)

        try:
            job.status = "processing"
            db.commit()

            response = self.create_document_scan(db, user, job.title, job.text)
            job.status = "completed"
            job.document_id = response.document_id
            job.error_message = ""
            db.commit()
            return response
        except Exception as exc:
            job.status = "failed"
            job.error_message = f"Scan processing failed: {exc}"
            db.commit()
            raise

    def list_scans(self, db: Session, user: User) -> List[ScanHistoryItem]:
        documents = (
            db.query(Document)
            .filter(Document.user_id == user.id)
            .order_by(Document.created_at.desc())
            .limit(20)
            .all()
        )
        return [
            ScanHistoryItem(
                document_id=document.id,
                title=document.title,
                word_count=document.word_count,
                ai_score=document.ai_score,
                plagiarism_score=document.plagiarism_score,
                created_at=document.created_at.isoformat(),
            )
            for document in documents
        ]

    def create_document_scan(self, db: Session, user: User, title: str, text: str) -> ScanResponse:
        sentences = self.embedding_search.chunk_sentences(text)
        word_count = len(text.split())
        self._enforce_scan_allowance(user, word_count)
        ai_score, ai_band, ai_signals = self.ai_detector.score_text(text)
        plagiarism_score, matches = self.plagiarism.score_sentences(sentences)
        summary = build_scan_summary(ai_score, plagiarism_score, len(matches))

        document = Document(
            id=str(uuid4()),
            user_id=user.id,
            title=title,
            text=text,
            word_count=word_count,
            ai_score=ai_score,
            plagiarism_score=plagiarism_score,
            ai_band=ai_band,
            summary=summary,
        )
        db.add(document)
        db.flush()

        sentence_embeddings = self.embedding_search.encode(sentences) if sentences else []

        for match in matches:
            db.add(
                Source(
                    document_id=document.id,
                    sentence=match.sentence,
                    source_url=str(match.source_url),
                    similarity=match.similarity,
                    match_type=match.match_type,
                    source_text=match.source_text,
                    source_kind=match.source_kind,
                    source_title=match.source_title,
                    retrieval_method=match.retrieval_method,
                )
            )

        for sentence, embedding in zip(sentences, sentence_embeddings):
            db.add(
                DocumentEmbedding(
                    document_id=document.id,
                    sentence=sentence,
                    embedding_json=json.dumps(embedding),
                )
            )

        db.add(
            UsageLedger(
                user_id=user.id,
                document_id=document.id,
                words_used=word_count,
                entry_type="scan",
            )
        )

        user.credits = max(0, user.credits - word_count)
        db.commit()

        return ScanResponse(
            document_id=document.id,
            title=title,
            word_count=word_count,
            ai_score=ai_score,
            plagiarism_score=plagiarism_score,
            ai_band=ai_band,
            ai_signals=ai_signals,
            matched_sources=matches,
            summary=summary,
        )

    def _enforce_scan_allowance(self, user: User, word_count: int) -> None:
        plan = get_plan(user.plan)
        if not plan:
            raise HTTPException(status_code=400, detail="User plan is invalid")
        if user.credits < word_count:
            raise HTTPException(
                status_code=402,
                detail=(
                    f"Not enough credits for this scan. Required {word_count}, "
                    f"remaining {user.credits}."
                ),
            )

    def _load_completed_response(self, db: Session, user: User, job: ScanJob) -> ScanResponse:
        document = (
            db.query(Document)
            .filter(Document.id == job.document_id, Document.user_id == user.id)
            .first()
        )
        if not document:
            raise HTTPException(status_code=404, detail="Completed document not found")

        sources = db.query(Source).filter(Source.document_id == document.id).all()
        _, _, ai_signals = self.ai_detector.score_text(document.text)

        return ScanResponse(
            document_id=document.id,
            title=document.title,
            word_count=document.word_count,
            ai_score=document.ai_score,
            plagiarism_score=document.plagiarism_score,
            ai_band=document.ai_band,
            ai_signals=ai_signals,
            matched_sources=[
                SourceMatch(
                    sentence=source.sentence,
                    source_url=source.source_url,
                    similarity=source.similarity,
                    match_type=source.match_type,
                    source_text=source.source_text,
                    source_kind=source.source_kind,
                    source_title=source.source_title,
                    retrieval_method=source.retrieval_method,
                )
                for source in sources
            ],
            summary=document.summary,
        )
