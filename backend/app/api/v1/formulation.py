from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.connection import get_db
from app.schemas.formulation import FormulationRequest, FormulationResponse
from app.services.formulation_service import classify

router = APIRouter(prefix="/formulation", tags=["formulation"])


@router.post("/classify", response_model=FormulationResponse)
def classify_formulation(payload: FormulationRequest, db: Session = Depends(get_db)):
    try:
        return classify(db, payload.model_dump())
    except Exception as exc:
        db.rollback()
        raise HTTPException(503, "Formulation classification is unavailable") from exc
