from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models import Document, DocumentChunk, Embedding
from app.rag.embeddings.multilingual import get_embedding_provider
from app.rag.retrieval.filters import apply_jurisdiction_filter


def semantic_search(db: Session, query: str, jurisdiction: str, limit: int | None = None):
    vector = get_embedding_provider().embed([query], is_query=True)[0]
    statement = select(DocumentChunk, Document).join(Document, Document.id == DocumentChunk.document_id).join(Embedding, Embedding.chunk_id == DocumentChunk.id)
    statement = apply_jurisdiction_filter(statement, jurisdiction)
    distance = Embedding.vector.cosine_distance(vector)
    statement = statement.order_by(distance).limit(limit or settings.retrieval_semantic_candidates)
    return [(chunk, doc, max(0.0, 1.0 - float(score))) for chunk, doc, score in db.execute(statement.add_columns(distance)).all()]
