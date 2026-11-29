"""Explicitly remove and rebuild RAG vectors; this is destructive to the RAG index only."""
import os
import sys

from sqlalchemy import delete
from app.db.connection import SessionLocal
from app.db.models import Document, DocumentChunk


def main() -> None:
    if os.environ.get("CONFIRM_REBUILD_INDEX") != "YES":
        raise SystemExit("Set CONFIRM_REBUILD_INDEX=YES to rebuild the derived RAG index. Source PDFs are not changed.")
    with SessionLocal.begin() as db:
        db.execute(delete(Document))
    from scripts.ingest_documents import run
    print(run())


if __name__ == "__main__":
    main()
