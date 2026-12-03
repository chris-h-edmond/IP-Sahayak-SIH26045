from app.db.models import Document, DocumentChunk


def build_citations(items: list[tuple[DocumentChunk, Document, float]]) -> list[dict]:
    return [{
        "citation_id": f"C{index}",
        "document_id": str(document.id),
        "document_name": document.title,
        "provision": chunk.provision,
        "page_start": chunk.page_start,
        "page_end": chunk.page_end,
        "authority": document.authority,
        "source_url": document.source_url,
        "version_date": document.version_date,
        "review_status": document.review_status,
        "chunk_id": str(chunk.id),
        "excerpt": chunk.text[:700],
        "similarity": round(float(score), 4),
        "citation_status": "VERIFIED" if document.review_status == "VERIFIED" else "UNVERIFIED",
    } for index, (chunk, document, score) in enumerate(items, 1)]
