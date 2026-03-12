from __future__ import annotations

from pydantic import BaseModel


class ReportResponse(BaseModel):
    document_id: str
    status: str
    download_url: str
