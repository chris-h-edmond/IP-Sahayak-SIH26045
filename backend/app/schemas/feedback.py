from uuid import UUID
from pydantic import BaseModel, Field


class FeedbackRequest(BaseModel):
    message_id: UUID | None = None
    rating: int = Field(ge=1, le=5)
    comment: str | None = Field(default=None, max_length=2000)


class FeedbackResponse(BaseModel):
    id: UUID
    status: str = "received"
