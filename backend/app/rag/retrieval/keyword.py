from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models import Document, DocumentChunk
from app.rag.retrieval.filters import apply_jurisdiction_filter


def keyword_search(db: Session, query: str, jurisdiction: str, limit: int | None = None):
    statement = select(DocumentChunk, Document).join(Document, Document.id == DocumentChunk.document_id)
    statement = apply_jurisdiction_filter(statement, jurisdiction)
    vector = func.to_tsvector("simple", DocumentChunk.text)
    terms = func.plainto_tsquery("simple", query)
    rank = func.ts_rank_cd(vector, terms)
    statement = statement.where(vector.op("@@")(terms)).order_by(rank.desc()).limit(limit or settings.retrieval_keyword_candidates)
    return [(chunk, doc, float(score)) for chunk, doc, score in db.execute(statement.add_columns(rank)).all()]
