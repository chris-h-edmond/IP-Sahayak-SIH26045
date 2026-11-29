from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.connection import get_db
from app.db.models import Feedback, Message
from app.schemas.feedback import FeedbackRequest

router = APIRouter(prefix="/feedback", tags=["feedback"])


@router.post("")
def submit_feedback(payload: FeedbackRequest, db: Session = Depends(get_db)):
    if payload.message_id and not db.get(Message, payload.message_id):
        raise HTTPException(404, "Message not found")
    feedback = Feedback(message_id=payload.message_id, rating=payload.rating, comment=payload.comment)
    db.add(feedback)
    db.commit()
    return {"id": feedback.id, "status": "received"}
