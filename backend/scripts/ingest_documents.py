"""Inspect, extract, chunk, embed, and incrementally index data/raw PDFs."""
from __future__ import annotations

import json
import logging
from collections import defaultdict
from pathlib import Path

from sqlalchemy import select

from app.core.config import settings
from app.db.connection import SessionLocal
from app.db.models import Document, DocumentChunk, DocumentVersion, Embedding, IngestionLog, SourceRelationship
from app.rag.embeddings.multilingual import get_embedding_provider
from app.rag.ingestion.duplicate_detector import exact_duplicate_groups
from app.rag.ingestion.metadata_extractor import load_metadata
from app.rag.ingestion.metadata_validator import validate_metadata
from app.rag.ingestion.pipeline import prepare_document
from app.rag.ingestion.scanner import scan_pdfs

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger("ingest")


def run() -> dict[str, int]:
    raw_dir = settings.data_dir / "raw"
    metadata = load_metadata(settings.data_dir / "metadata" / "metadata.csv")
    files = scan_pdfs(raw_dir)
    duplicate_paths = {item.path for group in exact_duplicate_groups(files) for item in group[1:]}
    counters: defaultdict[str, int] = defaultdict(int)
    db = SessionLocal()
    try:
        provider = get_embedding_provider()
        for item in files:
            path = item.path
            if not item.valid_pdf_signature:
                _log(db, path.name, item.sha256, "INVALID_PDF", "Missing %PDF- signature; original retained")
                counters["error"] += 1
                continue
            if path in duplicate_paths:
                canonical = db.scalar(select(Document).where(Document.sha256 == item.sha256))
                if canonical:
                    db.add(SourceRelationship(document_id=canonical.id, related_file_name=path.name, relationship_type="EXACT_DUPLICATE", review_status="PENDING_REVIEW", notes="SHA-256 matched; confirm title and source provenance before choosing canonical metadata."))
                    db.commit()
                _log(db, path.name, item.sha256, "EXACT_DUPLICATE", "Not embedded twice; source relationship awaits review")
                counters["duplicate"] += 1
                continue
            existing = db.scalar(select(Document).where(Document.sha256 == item.sha256))
            if existing:
                if existing.file_name != path.name:
                    db.add(SourceRelationship(document_id=existing.id, related_file_name=path.name, relationship_type="EXACT_DUPLICATE", review_status="PENDING_REVIEW", notes="SHA-256 matched an already indexed source."))
                    db.commit()
                counters["unchanged"] += 1
                continue
            try:
                prepared = prepare_document(path, provider.count_passage_tokens, settings.data_dir / "processed" / "ocr")
                full_text = "\n".join(text for _, text in prepared.pages)
                if not full_text.strip():
                    _log(db, path.name, item.sha256, "OCR_REQUIRED", "No selectable text extracted; run OCR on a copy")
                    counters["ocr_required"] += 1
                    continue
                page_count = len(prepared.pages)
                lang = prepared.language
                source = metadata.get(path.name, {})
                missing_metadata = validate_metadata(source)
                review_status = (source.get("review_status") or "UNVERIFIED") if not missing_metadata else "UNVERIFIED"
                same_file = db.scalar(select(Document).where(Document.file_name == path.name))
                doc_chunks = prepared.chunks
                if not doc_chunks:
                    _log(db, path.name, item.sha256, "NO_CHUNKS", "Text was extracted but no non-empty chunks were produced")
                    counters["error"] += 1
                    continue
                vectors = provider.embed([c.text for c in doc_chunks], is_query=False)
                if len(vectors) != len(doc_chunks):
                    raise ValueError("Embedding count does not match chunk count")
                if same_file:
                    document = same_file
                    document.chunks.clear()
                else:
                    document = Document(file_name=path.name, title=path.stem)
                document.sha256 = item.sha256
                document.page_count = page_count
                document.language = source.get("language") or lang
                document.jurisdiction = source.get("jurisdiction") or "UNKNOWN"
                document.authority = source.get("authority") or None
                document.document_type = source.get("document_type") or None
                document.version_date = source.get("version_date") or None
                document.effective_date = source.get("effective_date") or None
                document.source_url = source.get("source_url") or None
                document.amendment_status = source.get("amendment_status") or None
                document.review_status = review_status
                document.metadata_json = {"metadata_row": source, "metadata_missing_fields": missing_metadata, "feature_review": "PENDING_CONTENT_VERIFICATION", "ocr_required_pages": prepared.ocr_required_pages, "ocr_completed": prepared.ocr_completed}
                document.versions.append(DocumentVersion(
                    sha256=item.sha256,
                    version_date=source.get("version_date") or None,
                    effective_date=source.get("effective_date") or None,
                    amendment_status=source.get("amendment_status") or None,
                    review_status=review_status,
                    source_url=source.get("source_url") or None,
                ))
                document.chunks = [DocumentChunk(
                    chunk_index=chunk.chunk_index,
                    text=chunk.text,
                    page_start=chunk.page_start,
                    page_end=chunk.page_end,
                    provision=chunk.provision,
                    language=lang,
                    jurisdiction=document.jurisdiction,
                    feature_tags=[],
                    model_version=provider.model_version,
                    vector_record=Embedding(vector=vector, model_name=settings.embedding_model, model_version=provider.model_version),
                ) for chunk, vector in zip(doc_chunks, vectors)]
                db.add(document)
                db.flush()
                _log(db, path.name, item.sha256, "INDEXED", json.dumps({"pages": page_count, "chunks": len(doc_chunks), "language": lang, "review_status": review_status, "ocr_completed": prepared.ocr_completed, "ocr_required_pages": prepared.ocr_required_pages}))
                db.commit()
                counters["indexed"] += 1
                logger.info("indexed %s (%d chunks)", path.name, len(doc_chunks))
            except Exception as exc:
                db.rollback()
                _log(db, path.name, item.sha256, "ERROR", f"{type(exc).__name__}: {exc}")
                db.commit()
                counters["error"] += 1
                logger.exception("failed to ingest %s", path.name)
        return dict(counters)
    finally:
        db.close()


def _log(db, name: str, digest: str, status: str, detail: str) -> None:
    db.add(IngestionLog(file_name=name, sha256=digest, status=status, detail=detail))
    db.commit()


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
