from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db.connection import get_db
from app.db.models import Document

router = APIRouter(prefix="/documents", tags=["documents"])


@router.get("")
def list_documents(q: str | None = None, jurisdiction: str = Query(default="AUTO"), limit: int = Query(default=50, ge=1, le=200), db: Session = Depends(get_db)):
    statement = select(Document).order_by(Document.title).limit(limit)
    if q:
        statement = statement.where(Document.title.ilike(f"%{q}%"))
    if jurisdiction.upper() != "AUTO":
        statement = statement.where(Document.jurisdiction == jurisdiction.upper())
    return [{"id": doc.id, "title": doc.title, "file_name": doc.file_name, "jurisdiction": doc.jurisdiction, "language": doc.language, "authority": doc.authority, "review_status": doc.review_status, "page_count": doc.page_count} for doc in db.scalars(statement)]


@router.get("/{document_id}")
def get_document(document_id: UUID, db: Session = Depends(get_db)):
    doc = db.get(Document, document_id)
    if not doc:
        raise HTTPException(404, "Document not found")
    return {"id": doc.id, "title": doc.title, "file_name": doc.file_name, "sha256": doc.sha256, "page_count": doc.page_count, "language": doc.language, "jurisdiction": doc.jurisdiction, "authority": doc.authority, "document_type": doc.document_type, "version_date": doc.version_date, "effective_date": doc.effective_date, "source_url": doc.source_url, "amendment_status": doc.amendment_status, "review_status": doc.review_status, "metadata": doc.metadata_json}
