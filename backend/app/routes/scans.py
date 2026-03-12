from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.scan import ScanHistoryItem, ScanJobResponse, ScanRequest, ScanResponse
from app.services.scan_service import ScanService


router = APIRouter()
scan_service = ScanService()


@router.post("", response_model=ScanJobResponse)
def create_scan(
    payload: ScanRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ScanJobResponse:
    return scan_service.create_scan_job(db, current_user, payload)


@router.get("/jobs/{job_id}", response_model=ScanJobResponse)
def get_scan_job(
    job_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ScanJobResponse:
    return scan_service.get_scan_job(db, current_user, job_id)


@router.post("/jobs/{job_id}/process", response_model=ScanResponse)
def process_scan_job(
    job_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ScanResponse:
    return scan_service.process_scan_job(db, current_user, job_id)


@router.get("", response_model=List[ScanHistoryItem])
def list_scans(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[ScanHistoryItem]:
    return scan_service.list_scans(db, current_user)
