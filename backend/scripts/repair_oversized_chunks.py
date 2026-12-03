"""Split legacy indexed chunks that exceed the embedding model's input limit."""
from __future__ import annotations

import argparse
import json

from sqlalchemy import select

from app.core.config import settings
from app.db.connection import SessionLocal
from app.db.models import Document, DocumentChunk, Embedding
from app.rag.embeddings.multilingual import get_embedding_provider
from app.rag.processing.chunker import chunk_pages


def run(*, apply: bool) -> dict[str, int]:
    provider = get_embedding_provider()
    provider.embed(["initialize tokenizer"], is_query=False)
    tokenizer = provider._model.tokenizer
    limit = provider._model.max_seq_length
    db = SessionLocal()
    try:
        docs = db.scalars(select(Document).order_by(Document.file_name)).all()
        report = {"documents_scanned": 0, "oversized_chunks": 0, "replacement_chunks": 0, "documents_repaired": 0}
        for document in docs:
            original = sorted(document.chunks, key=lambda chunk: chunk.chunk_index)
            if not original:
                continue
            report["documents_scanned"] += 1
            rebuilt: list[dict] = []
            changed = False
            for chunk in original:
                token_length = len(tokenizer("passage: " + chunk.text, truncation=False)["input_ids"])
                if token_length <= limit:
                    vector = chunk.vector_record.vector if chunk.vector_record else None
                    rebuilt.append({"text": chunk.text, "chunk": chunk, "vector": vector})
                    continue
                changed = True
                report["oversized_chunks"] += 1
                parts = chunk_pages(
                    [(chunk.page_start or 1, chunk.text)],
                    target_tokens=350,
                    max_tokens=400,
                    overlap_tokens=0,
                    token_counter=provider.count_passage_tokens,
                )
                if len(parts) < 2 or any(
                    len(tokenizer("passage: " + part.text, truncation=False)["input_ids"]) > limit
                    for part in parts
                ):
                    raise ValueError(f"Unable to safely split chunk {chunk.id} in {document.file_name}")
                for part in parts:
                    rebuilt.append({"text": part.text, "chunk": chunk, "vector": None, "provision": chunk.provision})
            if not changed:
                continue
            report["replacement_chunks"] += len(rebuilt) - len(original)
            report["documents_repaired"] += 1
            if not apply:
                continue
            texts_to_embed = [item["text"] for item in rebuilt if item["vector"] is None]
            vectors = iter(provider.embed(texts_to_embed, is_query=False))
            for item in rebuilt:
                if item["vector"] is None:
                    item["vector"] = next(vectors)
            old_chunks = list(document.chunks)
            document.chunks.clear()
            db.flush()
            for index, item in enumerate(rebuilt):
                old = item["chunk"]
                chunk = DocumentChunk(
                    chunk_index=index,
                    text=item["text"],
                    page_start=old.page_start,
                    page_end=old.page_end,
                    provision=item.get("provision", old.provision),
                    language=old.language,
                    jurisdiction=old.jurisdiction,
                    feature_tags=old.feature_tags,
                    model_version=old.model_version,
                    vector_record=Embedding(
                        vector=item["vector"],
                        model_name=settings.embedding_model,
                        model_version=provider.model_version,
                    ),
                )
                document.chunks.append(chunk)
            db.commit()
        return report
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Write repaired chunks and embeddings; otherwise only report the repair plan")
    print(json.dumps(run(apply=parser.parse_args().apply), indent=2))
