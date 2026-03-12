from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.document import Document
from app.models.user import User
from app.schemas.report import ReportResponse


router = APIRouter()


@router.get("/{document_id}", response_model=ReportResponse)
def get_report(
    document_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ReportResponse:
    document = (
        db.query(Document)
        .filter(Document.id == document_id, Document.user_id == current_user.id)
        .first()
    )
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    return ReportResponse(
        document_id=document_id,
        status="ready",
        download_url=f"https://example.com/reports/{document_id}.pdf",
    )
