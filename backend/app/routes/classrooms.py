from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, File, UploadFile
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.api.permissions import require_capability
from app.database.session import get_db
from app.models.user import User
from app.schemas.classroom import (
    AssignmentCreate,
    AssignmentAnalysisJobResponse,
    AssignmentResponse,
    BatchSubmissionCreate,
    ClassroomCreate,
    ClassroomResponse,
    SubmissionCreate,
    SubmissionPairResponse,
    SubmissionResponse,
)
from app.services.classroom_service import ClassroomService


router = APIRouter()
classroom_service = ClassroomService()


@router.get("", response_model=List[ClassroomResponse])
def list_classrooms(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[ClassroomResponse]:
    require_capability(current_user, "classrooms")
    return classroom_service.list_classrooms(db, current_user)


@router.post("", response_model=ClassroomResponse)
def create_classroom(
    payload: ClassroomCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> ClassroomResponse:
    require_capability(current_user, "classrooms")
    return classroom_service.create_classroom(db, current_user, payload)


@router.get("/{classroom_id}/assignments", response_model=List[AssignmentResponse])
def list_assignments(
    classroom_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[AssignmentResponse]:
    require_capability(current_user, "classrooms")
    return classroom_service.list_assignments(db, current_user, classroom_id)


@router.post("/{classroom_id}/assignments", response_model=AssignmentResponse)
def create_assignment(
    classroom_id: str,
    payload: AssignmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> AssignmentResponse:
    require_capability(current_user, "classrooms")
    return classroom_service.create_assignment(db, current_user, classroom_id, payload)


@router.get("/assignments/{assignment_id}/submissions", response_model=List[SubmissionResponse])
def list_submissions(
    assignment_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[SubmissionResponse]:
    require_capability(current_user, "classrooms")
    return classroom_service.list_submissions(db, current_user, assignment_id)


@router.post("/assignments/{assignment_id}/submissions", response_model=SubmissionResponse)
def create_submission(
    assignment_id: str,
    payload: SubmissionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SubmissionResponse:
    require_capability(current_user, "classrooms")
    return classroom_service.create_submission(db, current_user, assignment_id, payload)


@router.post("/assignments/{assignment_id}/submissions/batch", response_model=List[SubmissionResponse])
def create_submissions_batch(
    assignment_id: str,
    payload: BatchSubmissionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[SubmissionResponse]:
    require_capability(current_user, "classrooms")
    return classroom_service.create_submissions_batch(db, current_user, assignment_id, payload)


@router.get(
    "/assignments/{assignment_id}/similarity",
    response_model=List[SubmissionPairResponse],
)
def list_similarity_pairs(
    assignment_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[SubmissionPairResponse]:
    require_capability(current_user, "assignment_similarity")
    return classroom_service.list_similarity_pairs(db, current_user, assignment_id)


@router.post(
    "/assignments/{assignment_id}/similarity/analyze",
    response_model=List[SubmissionPairResponse],
)
def analyze_assignment_similarity(
    assignment_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[SubmissionPairResponse]:
    require_capability(current_user, "assignment_similarity")
    return classroom_service.analyze_assignment_similarity(db, current_user, assignment_id)


@router.post(
    "/assignments/{assignment_id}/similarity/jobs",
    response_model=AssignmentAnalysisJobResponse,
)
def create_analysis_job(
    assignment_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> AssignmentAnalysisJobResponse:
    require_capability(current_user, "assignment_similarity")
    return classroom_service.create_analysis_job(db, current_user, assignment_id)


@router.get(
    "/assignments/{assignment_id}/similarity/jobs/{job_id}",
    response_model=AssignmentAnalysisJobResponse,
)
def get_analysis_job(
    assignment_id: str,
    job_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> AssignmentAnalysisJobResponse:
    require_capability(current_user, "assignment_similarity")
    return classroom_service.get_analysis_job(db, current_user, assignment_id, job_id)


@router.post(
    "/assignments/{assignment_id}/similarity/jobs/{job_id}/process",
    response_model=List[SubmissionPairResponse],
)
def process_analysis_job(
    assignment_id: str,
    job_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[SubmissionPairResponse]:
    require_capability(current_user, "assignment_similarity")
    return classroom_service.process_analysis_job(db, current_user, assignment_id, job_id)


@router.post("/assignments/{assignment_id}/submissions/import", response_model=List[SubmissionResponse])
async def import_submissions_csv(
    assignment_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> List[SubmissionResponse]:
    require_capability(current_user, "csv_import")
    content = await file.read()
    return classroom_service.import_submissions_csv(db, current_user, assignment_id, content)


@router.get("/assignments/{assignment_id}/similarity/export")
def export_similarity_report(
    assignment_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Response:
    require_capability(current_user, "reports_export")
    report_csv = classroom_service.export_similarity_report(db, current_user, assignment_id)
    return Response(
        content=report_csv,
        media_type="text/csv",
        headers={
            "Content-Disposition": f'attachment; filename="assignment-{assignment_id}-similarity.csv"'
        },
    )
