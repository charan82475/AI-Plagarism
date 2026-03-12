from __future__ import annotations

import json
import csv
import io
from itertools import combinations
from typing import List, Tuple

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.embeddings.service import get_embedding_service
from app.models.classroom import (
    Assignment,
    AssignmentAnalysisJob,
    Classroom,
    Submission,
    SubmissionSimilarityPair,
)
from app.models.document import Document
from app.models.document_embedding import DocumentEmbedding
from app.models.user import User
from app.services.scan_service import ScanService
from app.workers.queue_service import get_queue_service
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


class ClassroomService:
    def __init__(self) -> None:
        self.embedding_service = get_embedding_service()
        self.scan_service = ScanService()
        self.queue_service = get_queue_service()

    def list_classrooms(self, db: Session, user: User) -> List[ClassroomResponse]:
        classrooms = (
            db.query(Classroom)
            .filter(Classroom.owner_id == user.id)
            .order_by(Classroom.created_at.desc())
            .all()
        )
        return [
            ClassroomResponse(
                id=item.id,
                name=item.name,
                description=item.description,
                created_at=item.created_at.isoformat(),
            )
            for item in classrooms
        ]

    def create_classroom(self, db: Session, user: User, payload: ClassroomCreate) -> ClassroomResponse:
        classroom = Classroom(
            owner_id=user.id,
            name=payload.name,
            description=payload.description,
        )
        db.add(classroom)
        db.commit()
        db.refresh(classroom)
        return ClassroomResponse(
            id=classroom.id,
            name=classroom.name,
            description=classroom.description,
            created_at=classroom.created_at.isoformat(),
        )

    def list_assignments(self, db: Session, user: User, classroom_id: str) -> List[AssignmentResponse]:
        classroom = self._get_classroom(db, user, classroom_id)
        assignments = (
            db.query(Assignment)
            .filter(Assignment.classroom_id == classroom.id)
            .order_by(Assignment.created_at.desc())
            .all()
        )
        return [
            AssignmentResponse(
                id=item.id,
                classroom_id=item.classroom_id,
                title=item.title,
                instructions=item.instructions,
                created_at=item.created_at.isoformat(),
            )
            for item in assignments
        ]

    def create_assignment(
        self,
        db: Session,
        user: User,
        classroom_id: str,
        payload: AssignmentCreate,
    ) -> AssignmentResponse:
        classroom = self._get_classroom(db, user, classroom_id)
        assignment = Assignment(
            classroom_id=classroom.id,
            title=payload.title,
            instructions=payload.instructions,
        )
        db.add(assignment)
        db.commit()
        db.refresh(assignment)
        return AssignmentResponse(
            id=assignment.id,
            classroom_id=assignment.classroom_id,
            title=assignment.title,
            instructions=assignment.instructions,
            created_at=assignment.created_at.isoformat(),
        )

    def list_submissions(self, db: Session, user: User, assignment_id: str) -> List[SubmissionResponse]:
        assignment = self._get_assignment(db, user, assignment_id)
        submissions = (
            db.query(Submission)
            .filter(Submission.assignment_id == assignment.id)
            .order_by(Submission.created_at.desc())
            .all()
        )
        return [
            SubmissionResponse(
                id=item.id,
                assignment_id=item.assignment_id,
                student_name=item.student_name,
                student_identifier=item.student_identifier,
                document_id=item.document_id,
                created_at=item.created_at.isoformat(),
            )
            for item in submissions
        ]

    def create_submission(
        self,
        db: Session,
        user: User,
        assignment_id: str,
        payload: SubmissionCreate,
    ) -> SubmissionResponse:
        assignment = self._get_assignment(db, user, assignment_id)
        document = self._resolve_submission_document(db, user, payload)

        submission = Submission(
            assignment_id=assignment.id,
            student_name=payload.student_name,
            student_identifier=payload.student_identifier,
            document_id=document.id,
        )
        db.add(submission)
        db.commit()
        db.refresh(submission)
        return SubmissionResponse(
            id=submission.id,
            assignment_id=submission.assignment_id,
            student_name=submission.student_name,
            student_identifier=submission.student_identifier,
            document_id=submission.document_id,
            created_at=submission.created_at.isoformat(),
        )

    def create_submissions_batch(
        self,
        db: Session,
        user: User,
        assignment_id: str,
        payload: BatchSubmissionCreate,
    ) -> List[SubmissionResponse]:
        assignment = self._get_assignment(db, user, assignment_id)
        created: List[SubmissionResponse] = []
        for submission_payload in payload.submissions:
            document = self._resolve_submission_document(db, user, submission_payload)
            submission = Submission(
                assignment_id=assignment.id,
                student_name=submission_payload.student_name,
                student_identifier=submission_payload.student_identifier,
                document_id=document.id,
            )
            db.add(submission)
            db.flush()
            created.append(
                SubmissionResponse(
                    id=submission.id,
                    assignment_id=submission.assignment_id,
                    student_name=submission.student_name,
                    student_identifier=submission.student_identifier,
                    document_id=submission.document_id,
                    created_at=submission.created_at.isoformat(),
                )
            )

        db.commit()
        return created

    def import_submissions_csv(
        self,
        db: Session,
        user: User,
        assignment_id: str,
        content: bytes,
    ) -> List[SubmissionResponse]:
        try:
            text = content.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise HTTPException(status_code=400, detail="CSV must be UTF-8 encoded") from exc

        reader = csv.DictReader(io.StringIO(text))
        if not reader.fieldnames:
            raise HTTPException(status_code=400, detail="CSV is missing a header row")

        submissions: List[SubmissionCreate] = []
        for row in reader:
            student_name = (row.get("student_name") or "").strip()
            student_identifier = (row.get("student_identifier") or "").strip()
            document_id = (row.get("document_id") or "").strip() or None
            title = (row.get("title") or "").strip() or None
            submission_text = (row.get("text") or "").strip() or None

            if not student_name:
                continue

            submissions.append(
                SubmissionCreate(
                    student_name=student_name,
                    student_identifier=student_identifier,
                    document_id=document_id,
                    title=title,
                    text=submission_text,
                )
            )

        if not submissions:
            raise HTTPException(status_code=400, detail="CSV contained no valid submissions")

        return self.create_submissions_batch(
            db,
            user,
            assignment_id,
            BatchSubmissionCreate(submissions=submissions),
        )

    def analyze_assignment_similarity(
        self,
        db: Session,
        user: User,
        assignment_id: str,
    ) -> List[SubmissionPairResponse]:
        assignment = self._get_assignment(db, user, assignment_id)
        submissions = (
            db.query(Submission)
            .filter(Submission.assignment_id == assignment.id)
            .all()
        )

        db.query(SubmissionSimilarityPair).filter(
            SubmissionSimilarityPair.assignment_id == assignment.id
        ).delete()
        db.commit()

        results: List[SubmissionPairResponse] = []
        for left, right in combinations(submissions, 2):
            score, matched_sentence = self._compare_submission_pair(db, left.document_id, right.document_id)
            if score < 0.58:
                continue

            pair = SubmissionSimilarityPair(
                assignment_id=assignment.id,
                submission_a_id=left.id,
                submission_b_id=right.id,
                similarity_score=score,
                matched_sentence=matched_sentence,
            )
            db.add(pair)
            db.flush()

            results.append(
                SubmissionPairResponse(
                    id=pair.id,
                    submission_a_id=pair.submission_a_id,
                    submission_b_id=pair.submission_b_id,
                    submission_a_student_name=left.student_name,
                    submission_b_student_name=right.student_name,
                    similarity_score=pair.similarity_score,
                    matched_sentence=pair.matched_sentence,
                    created_at=pair.created_at.isoformat(),
                )
            )

        db.commit()
        results.sort(key=lambda item: item.similarity_score, reverse=True)
        return results

    def create_analysis_job(
        self,
        db: Session,
        user: User,
        assignment_id: str,
    ) -> AssignmentAnalysisJobResponse:
        assignment = self._get_assignment(db, user, assignment_id)
        job = AssignmentAnalysisJob(
            assignment_id=assignment.id,
            user_id=user.id,
            status="queued",
        )
        db.add(job)
        db.commit()
        db.refresh(job)
        dispatch = self.queue_service.enqueue_assignment_analysis_job(job.id)

        if dispatch.status == "failed":
            job.error_message = dispatch.message
            db.commit()

        return AssignmentAnalysisJobResponse(
            job_id=job.id,
            assignment_id=assignment.id,
            status=job.status,
            message=dispatch.message,
        )

    def get_analysis_job(
        self,
        db: Session,
        user: User,
        assignment_id: str,
        job_id: str,
    ) -> AssignmentAnalysisJobResponse:
        assignment = self._get_assignment(db, user, assignment_id)
        job = (
            db.query(AssignmentAnalysisJob)
            .filter(
                AssignmentAnalysisJob.id == job_id,
                AssignmentAnalysisJob.assignment_id == assignment.id,
                AssignmentAnalysisJob.user_id == user.id,
            )
            .first()
        )
        if not job:
            raise HTTPException(status_code=404, detail="Analysis job not found")

        message = "Assignment analysis completed." if job.status == "completed" else "Assignment analysis pending."
        if job.status == "failed" and job.error_message:
            message = job.error_message

        return AssignmentAnalysisJobResponse(
            job_id=job.id,
            assignment_id=assignment.id,
            status=job.status,
            message=message,
        )

    def process_analysis_job(
        self,
        db: Session,
        user: User,
        assignment_id: str,
        job_id: str,
    ) -> List[SubmissionPairResponse]:
        assignment = self._get_assignment(db, user, assignment_id)
        job = (
            db.query(AssignmentAnalysisJob)
            .filter(
                AssignmentAnalysisJob.id == job_id,
                AssignmentAnalysisJob.assignment_id == assignment.id,
                AssignmentAnalysisJob.user_id == user.id,
            )
            .first()
        )
        if not job:
            raise HTTPException(status_code=404, detail="Analysis job not found")

        if job.status == "completed":
            return self.list_similarity_pairs(db, user, assignment.id)

        try:
            job.status = "processing"
            db.commit()
            result = self.analyze_assignment_similarity(db, user, assignment.id)
            job.status = "completed"
            job.error_message = ""
            db.commit()
            return result
        except Exception as exc:
            job.status = "failed"
            job.error_message = f"Assignment analysis failed: {exc}"
            db.commit()
            raise

    def export_similarity_report(
        self,
        db: Session,
        user: User,
        assignment_id: str,
    ) -> str:
        assignment = self._get_assignment(db, user, assignment_id)
        pairs = self.list_similarity_pairs(db, user, assignment.id)

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(
            [
                "submission_a_student_name",
                "submission_b_student_name",
                "similarity_score",
                "matched_sentence",
                "created_at",
            ]
        )
        for pair in pairs:
            writer.writerow(
                [
                    pair.submission_a_student_name,
                    pair.submission_b_student_name,
                    pair.similarity_score,
                    pair.matched_sentence,
                    pair.created_at,
                ]
            )

        return output.getvalue()

    def list_similarity_pairs(
        self,
        db: Session,
        user: User,
        assignment_id: str,
    ) -> List[SubmissionPairResponse]:
        assignment = self._get_assignment(db, user, assignment_id)
        submissions = (
            db.query(Submission)
            .filter(Submission.assignment_id == assignment.id)
            .all()
        )
        submission_lookup = {item.id: item.student_name for item in submissions}
        pairs = (
            db.query(SubmissionSimilarityPair)
            .filter(SubmissionSimilarityPair.assignment_id == assignment.id)
            .order_by(SubmissionSimilarityPair.similarity_score.desc())
            .all()
        )
        return [
            SubmissionPairResponse(
                id=item.id,
                submission_a_id=item.submission_a_id,
                submission_b_id=item.submission_b_id,
                submission_a_student_name=submission_lookup.get(item.submission_a_id, ""),
                submission_b_student_name=submission_lookup.get(item.submission_b_id, ""),
                similarity_score=item.similarity_score,
                matched_sentence=item.matched_sentence,
                created_at=item.created_at.isoformat(),
            )
            for item in pairs
        ]

    def _compare_submission_pair(
        self,
        db: Session,
        left_document_id: str,
        right_document_id: str,
    ) -> Tuple[float, str]:
        left_embeddings = (
            db.query(DocumentEmbedding)
            .filter(DocumentEmbedding.document_id == left_document_id)
            .all()
        )
        right_embeddings = (
            db.query(DocumentEmbedding)
            .filter(DocumentEmbedding.document_id == right_document_id)
            .all()
        )
        if not left_embeddings or not right_embeddings:
            return 0.0, ""

        best_score = 0.0
        best_sentence = ""
        right_vectors = [
            (item.sentence, json.loads(item.embedding_json))
            for item in right_embeddings
        ]

        for left in left_embeddings:
            left_vector = json.loads(left.embedding_json)
            for right_sentence, right_vector in right_vectors:
                score = self.embedding_service.cosine_similarity(left_vector, right_vector)
                if score > best_score:
                    best_score = score
                    best_sentence = left.sentence if len(left.sentence) >= len(right_sentence) else right_sentence

        return round(min(best_score, 0.99), 2), best_sentence

    def _get_classroom(self, db: Session, user: User, classroom_id: str) -> Classroom:
        classroom = (
            db.query(Classroom)
            .filter(Classroom.id == classroom_id, Classroom.owner_id == user.id)
            .first()
        )
        if not classroom:
            raise HTTPException(status_code=404, detail="Classroom not found")
        return classroom

    def _get_assignment(self, db: Session, user: User, assignment_id: str) -> Assignment:
        assignment = (
            db.query(Assignment)
            .join(Classroom, Classroom.id == Assignment.classroom_id)
            .filter(Assignment.id == assignment_id, Classroom.owner_id == user.id)
            .first()
        )
        if not assignment:
            raise HTTPException(status_code=404, detail="Assignment not found")
        return assignment

    def _resolve_submission_document(
        self,
        db: Session,
        user: User,
        payload: SubmissionCreate,
    ) -> Document:
        if payload.document_id:
            document = (
                db.query(Document)
                .filter(Document.id == payload.document_id, Document.user_id == user.id)
                .first()
            )
            if not document:
                raise HTTPException(status_code=404, detail="Document not found")
            return document

        if not payload.text:
            raise HTTPException(
                status_code=400,
                detail="Provide either an existing document_id or submission text",
            )

        title = payload.title or f"{payload.student_name} submission"
        scan_result = self.scan_service.create_document_scan(
            db,
            user,
            title,
            payload.text,
        )
        document = (
            db.query(Document)
            .filter(Document.id == scan_result.document_id, Document.user_id == user.id)
            .first()
        )
        if not document:
            raise HTTPException(status_code=500, detail="Submission document creation failed")
        return document
