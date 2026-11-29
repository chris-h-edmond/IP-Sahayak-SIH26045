from pydantic import BaseModel


class Citation(BaseModel):
    citation_id: str
    document_id: str
    document_name: str
    provision: str | None = None
    page_start: int | None = None
    page_end: int | None = None
    authority: str | None = None
    source_url: str | None = None
    version_date: str | None = None
    review_status: str
    chunk_id: str
    excerpt: str
    similarity: float
    citation_status: str
