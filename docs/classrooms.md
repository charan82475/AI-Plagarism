# Classrooms

## Purpose

The classroom workflow turns document-level scanning into an educator product.

Core entities:

- `classrooms`
- `assignments`
- `submissions`
- `submission_similarity_pairs`

## Current Flow

1. Teacher creates a classroom
2. Teacher creates an assignment
3. Teacher scans essays into documents
4. Teacher links existing documents or creates submissions directly from pasted student text
5. Teacher can batch paste multiple submissions
6. Teacher can import a CSV of submissions
7. Teacher runs assignment similarity analysis
8. Teacher downloads a similarity report
9. System stores flagged submission pairs

## Current API Surface

- `GET /api/v1/classrooms`
- `POST /api/v1/classrooms`
- `GET /api/v1/classrooms/{classroom_id}/assignments`
- `POST /api/v1/classrooms/{classroom_id}/assignments`
- `GET /api/v1/classrooms/assignments/{assignment_id}/submissions`
- `POST /api/v1/classrooms/assignments/{assignment_id}/submissions`
- `POST /api/v1/classrooms/assignments/{assignment_id}/submissions/batch`
- `POST /api/v1/classrooms/assignments/{assignment_id}/submissions/import`
- `GET /api/v1/classrooms/assignments/{assignment_id}/similarity`
- `POST /api/v1/classrooms/assignments/{assignment_id}/similarity/analyze`
- `POST /api/v1/classrooms/assignments/{assignment_id}/similarity/jobs`
- `GET /api/v1/classrooms/assignments/{assignment_id}/similarity/jobs/{job_id}`
- `POST /api/v1/classrooms/assignments/{assignment_id}/similarity/jobs/{job_id}/process`
- `GET /api/v1/classrooms/assignments/{assignment_id}/similarity/export`

## Current Limitations

- submissions are attached from existing scanned documents
- there is no batch upload UI yet
- similarity analysis is still API-triggered
- batch upload is paste-based, not file-based
- CSV import supports `student_name`, `student_identifier`, `title`, `text`, and `document_id`
- the classroom UI can download a starter CSV template

## Recommended Next Upgrades

1. batch submission upload from the classroom UI
2. background job processing for assignment analysis
3. enriched similarity reports with student names and document titles
4. class-level filters and exportable teacher reports
