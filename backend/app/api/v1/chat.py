from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.connection import get_db
from app.db.models import Conversation
from app.schemas.chat import ChatRequest, ChatResponse
from app.schemas.common import Jurisdiction, Language
from app.services.chat_service import chat_service
from app.services.conversation_service import conversation_service

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def chat(payload: ChatRequest, db: Session = Depends(get_db)):
    try:
        return chat_service.chat(db, payload.conversation_id, payload.message, payload.jurisdiction.value, payload.language.value)
    except LookupError as exc:
        db.rollback()
        raise HTTPException(404, str(exc)) from exc
    except Exception as exc:
        db.rollback()
        raise HTTPException(503, "Chat service is unavailable; check database and model configuration") from exc


@router.get("/history")
def history(limit: int = Query(default=50, ge=1, le=100), db: Session = Depends(get_db)):
    try:
        return [{"id": item.id, "title": item.title, "jurisdiction": item.jurisdiction, "language": item.language, "updated_at": item.updated_at} for item in conversation_service.history(db, limit)]
    except Exception as exc:
        raise HTTPException(503, "Conversation history is unavailable") from exc


@router.get("/{conversation_id}")
def get_conversation(conversation_id: UUID, db: Session = Depends(get_db)):
    try:
        items = conversation_service.messages(db, conversation_id)
        conversation = db.get(Conversation, conversation_id)
        return {"conversation_id": conversation_id, "title": conversation.title, "messages": items}
    except LookupError as exc:
        raise HTTPException(404, str(exc)) from exc


@router.delete("/{conversation_id}", status_code=204)
def delete_conversation(conversation_id: UUID, db: Session = Depends(get_db)):
    item = db.get(Conversation, conversation_id)
    if not item:
        raise HTTPException(404, "Conversation not found")
    db.delete(item)
    db.commit()
