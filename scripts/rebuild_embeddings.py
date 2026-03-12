from __future__ import annotations

import json
import os
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
os.chdir(BACKEND)
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

from app.database.session import SessionLocal  # noqa: E402
from app.embeddings.service import get_embedding_service  # noqa: E402
from app.models.document import Document  # noqa: E402
from app.models.document_embedding import DocumentEmbedding  # noqa: E402


def rebuild_embeddings() -> int:
    embedding_service = get_embedding_service()
    db = SessionLocal()

    try:
        documents = db.query(Document).order_by(Document.created_at.asc()).all()
        db.query(DocumentEmbedding).delete()
        db.commit()

        rebuilt_documents = 0
        rebuilt_sentences = 0

        for document in documents:
            sentences = embedding_service.chunk_sentences(document.text)
            if not sentences:
                continue

            vectors = embedding_service.encode(sentences)
            for sentence, vector in zip(sentences, vectors):
                db.add(
                    DocumentEmbedding(
                        document_id=document.id,
                        sentence=sentence,
                        embedding_json=json.dumps(list(vector)),
                    )
                )
                rebuilt_sentences += 1

            rebuilt_documents += 1

        db.commit()

        print(
            f"Rebuilt embeddings for {rebuilt_documents} documents "
            f"and {rebuilt_sentences} sentence chunks using "
            f"{embedding_service.provider.provider_name}."
        )
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(rebuild_embeddings())
