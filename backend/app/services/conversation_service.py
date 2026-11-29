from uuid import UUID
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Conversation, Message


class ConversationService:
    def get_or_create(self, db: Session, conversation_id: UUID | None, jurisdiction: str, language: str, title: str) -> Conversation:
        if conversation_id:
            conversation = db.get(Conversation, conversation_id)
            if not conversation:
                raise LookupError("Conversation not found")
            return conversation
        conversation = Conversation(title=title[:240], jurisdiction=jurisdiction, language=language)
        db.add(conversation)
        db.flush()
        return conversation

    def add_message(self, db: Session, conversation_id: UUID, role: str, content: str, status: str | None = None, citations: list | None = None) -> Message:
        message = Message(conversation_id=conversation_id, role=role, content=content, evidence_status=status, citations=citations or [])
        db.add(message)
        db.flush()
        return message

    def history(self, db: Session, limit: int = 50) -> list[Conversation]:
        statement = select(Conversation).order_by(Conversation.updated_at.desc()).limit(limit)
        return list(db.scalars(statement))

    def messages(self, db: Session, conversation_id: UUID) -> list[Message]:
        if not db.get(Conversation, conversation_id):
            raise LookupError("Conversation not found")
        statement = select(Message).where(Message.conversation_id == conversation_id).order_by(Message.created_at)
        return list(db.scalars(statement))

    def recent_context(self, db: Session, conversation_id: UUID, limit: int = 8) -> list[Message]:
        statement = select(Message).where(Message.conversation_id == conversation_id).order_by(Message.created_at.desc()).limit(limit)
        return list(reversed(list(db.scalars(statement))))


conversation_service = ConversationService()
