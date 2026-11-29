from app.db.models import Document, DocumentChunk


def validate_evidence(items: list[tuple[DocumentChunk, Document, float]]) -> tuple[str, list[str]]:
    errors = []
    if not items:
        errors.append("No matching evidence was retrieved")
        return "INSUFFICIENT_EVIDENCE", errors
    if any(document.review_status == "CONFLICTING" or document.metadata_json.get("conflict_status") for _, document, _ in items):
        return "CONFLICTING_SOURCES", ["Retrieved source versions are marked as conflicting"]
    unverified = []
    for chunk, document, score in items:
        if not chunk.text.strip():
            errors.append(f"Chunk {chunk.id} has no text")
        if document.review_status != "VERIFIED":
            unverified.append(f"Source {document.title} is {document.review_status.lower()}")
    if errors:
        return "UNVERIFIED_SOURCE", errors
    verified = [item for item in items if item[1].review_status == "VERIFIED"]
    if verified and unverified:
        return "PARTIALLY_SUPPORTED", unverified
    if unverified:
        return "UNVERIFIED_SOURCE", unverified
    return "SUPPORTED", []
