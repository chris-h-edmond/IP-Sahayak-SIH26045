from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import settings
from app.lifespan import lifespan

app = FastAPI(title=settings.app_name, version="0.1.0", description="Evidence-grounded preliminary IP and Ayurveda regulatory guidance.", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origin_list, allow_credentials=True, allow_methods=["GET", "POST", "DELETE"], allow_headers=["*"])
app.include_router(api_router, prefix=settings.api_v1_prefix)


@app.get("/")
def root():
    return {"name": settings.app_name, "api": settings.api_v1_prefix, "docs": "/docs"}
