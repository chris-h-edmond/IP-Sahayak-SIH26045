from fastapi import APIRouter
from app.api.v1 import chat, documents, feedback, formulation, health

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(chat.router)
api_router.include_router(formulation.router)
api_router.include_router(documents.router)
api_router.include_router(feedback.router)
