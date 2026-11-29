from app.rag.processing.chunker import TextChunk


def validate_chunks(chunks: list[TextChunk]) -> list[str]:
    errors = []
    for index, chunk in enumerate(chunks):
        if not chunk.text.strip():
            errors.append(f"chunk {index} is empty")
        if chunk.page_start and chunk.page_end and chunk.page_start > chunk.page_end:
            errors.append(f"chunk {index} has invalid page range")
    return errors
