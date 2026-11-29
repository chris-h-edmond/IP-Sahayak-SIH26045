from uuid import UUID
from sqlalchemy.orm import Session

from app.rag.generation.prompts import DISCLAIMER
from app.rag.rag_service import rag_service
from app.services.conversation_service import conversation_service


class ChatService:
    def chat(self, db: Session, conversation_id: UUID | None, message: str, jurisdiction: str, language: str) -> dict:
        conversation = conversation_service.get_or_create(db, conversation_id, jurisdiction, language, message)
        prior_messages = conversation_service.recent_context(db, conversation.id)
        conversation_service.add_message(db, conversation.id, "user", message)
        context = [{"role": item.role, "content": item.content} for item in prior_messages]
        generated = rag_service.answer(db, message, jurisdiction, language, context)
        assistant = conversation_service.add_message(db, conversation.id, "assistant", generated["answer"], generated["evidence_status"], generated.get("citations", []))
        jurisdiction = generated.get("jurisdiction", jurisdiction)
        conversation.jurisdiction = jurisdiction
        language = generated.get("language", language)
        conversation.language = language
        db.commit()
        return {"conversation_id": conversation.id, "message_id": assistant.id, "answer": generated["answer"], "jurisdiction": jurisdiction, "language": language, "topic": generated.get("topic", "GENERAL"), "evidence_status": generated["evidence_status"], "citations": generated.get("citations", []), "abstained": generated["abstained"], "disclaimer": DISCLAIMER}


chat_service = ChatService()
