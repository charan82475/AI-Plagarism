from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class ClassroomCreate(BaseModel):
    name: str = Field(min_length=3, max_length=120)
    description: str = Field(default="", max_length=1000)


class AssignmentCreate(BaseModel):
    title: str = Field(min_length=3, max_length=120)
    instructions: str = Field(default="", max_length=2000)


class SubmissionCreate(BaseModel):
    student_name: str = Field(min_length=2, max_length=120)
    student_identifier: str = Field(default="", max_length=120)
    document_id: Optional[str] = None
    title: Optional[str] = Field(default=None, max_length=120)
    text: Optional[str] = Field(default=None, max_length=50000)


class BatchSubmissionCreate(BaseModel):
    submissions: List[SubmissionCreate]


class ClassroomResponse(BaseModel):
    id: str
    name: str
    description: str
    created_at: str


class AssignmentResponse(BaseModel):
    id: str
    classroom_id: str
    title: str
    instructions: str
    created_at: str


class SubmissionResponse(BaseModel):
    id: str
    assignment_id: str
    student_name: str
    student_identifier: str
    document_id: str
    created_at: str


class SubmissionPairResponse(BaseModel):
    id: str
    submission_a_id: str
    submission_b_id: str
    submission_a_student_name: str
    submission_b_student_name: str
    similarity_score: float
    matched_sentence: str
    created_at: str


class AssignmentAnalysisJobResponse(BaseModel):
    job_id: str
    assignment_id: str
    status: str
    message: str
