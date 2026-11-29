from uuid import UUID
from pydantic import BaseModel, Field
from app.schemas.common import APIModel, Jurisdiction, Language
from app.schemas.citation import Citation


class ChatRequest(BaseModel):
    conversation_id: UUID | None = None
    message: str = Field(min_length=2, max_length=12000)
    jurisdiction: Jurisdiction = Jurisdiction.AUTO
    language: Language = Language.AUTO


class ChatResponse(APIModel):
    conversation_id: UUID
    message_id: UUID
    answer: str
    jurisdiction: Jurisdiction
    language: Language
    topic: str
    evidence_status: str
    citations: list[Citation]
    abstained: bool
    disclaimer: str


class MessageResponse(APIModel):
    id: UUID
    role: str
    content: str
    evidence_status: str | None
    citations: list[dict]
    created_at: str


class ConversationResponse(APIModel):
    id: UUID
    title: str
    jurisdiction: str
    language: str
    updated_at: str
