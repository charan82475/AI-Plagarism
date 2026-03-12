from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.similarity import SimilarDocument
from app.services.similarity_service import SimilarityService


router = APIRouter()
similarity_service = SimilarityService()


@router.get("/{document_id}", response_model=List[SimilarDocument])
def get_similar_documents(
    document_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[SimilarDocument]:
    return similarity_service.find_similar_documents(db, current_user, document_id)
