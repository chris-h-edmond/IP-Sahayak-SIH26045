from sqlalchemy.orm import Session
from app.rag.domains.formulation import FormulationFacts
from app.rag.rag_service import rag_service


def classify(db: Session, payload: dict):
    return rag_service.classify_formulation(db, FormulationFacts(**payload))
