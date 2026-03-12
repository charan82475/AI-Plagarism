from __future__ import annotations

from sqlalchemy.orm import Session

from app.database.session import SessionLocal
from app.models.classroom import AssignmentAnalysisJob, Assignment
from app.models.scan_job import ScanJob
from app.models.user import User
from app.services.classroom_service import ClassroomService
from app.services.scan_service import ScanService


def process_scan_job_task(job_id: str) -> None:
    db: Session = SessionLocal()
    try:
        scan_job = db.query(ScanJob).filter(ScanJob.id == job_id).first()
        if not scan_job:
            return

        user = scan_job.user
        if not user:
            return

        service = ScanService()
        service.process_scan_job(db, user, job_id)
    finally:
        db.close()


def process_assignment_analysis_job_task(job_id: str) -> None:
    db: Session = SessionLocal()
    try:
        job = db.query(AssignmentAnalysisJob).filter(AssignmentAnalysisJob.id == job_id).first()
        if not job:
            return

        user = db.query(User).filter(User.id == job.user_id).first()
        assignment = db.query(Assignment).filter(Assignment.id == job.assignment_id).first()
        if not user or not assignment:
            return

        service = ClassroomService()
        service.process_analysis_job(db, user, assignment.id, job.id)
    finally:
        db.close()
