from __future__ import annotations

from uuid import uuid4

from sqlalchemy import Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Source(Base):
    __tablename__ = "sources"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    document_id: Mapped[str] = mapped_column(String(36), ForeignKey("documents.id"), index=True)
    sentence: Mapped[str] = mapped_column(Text)
    source_url: Mapped[str] = mapped_column(Text)
    similarity: Mapped[float] = mapped_column(Float)
    match_type: Mapped[str] = mapped_column(String(20), default="exact")
    source_text: Mapped[str] = mapped_column(Text, default="")
    source_kind: Mapped[str] = mapped_column(String(20), default="reference")
    source_title: Mapped[str] = mapped_column(String(255), default="")
    retrieval_method: Mapped[str] = mapped_column(String(40), default="seed_corpus")

    document: Mapped["Document"] = relationship(back_populates="sources")
