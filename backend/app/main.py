from fastapi import APIRouter, FastAPI

from app.api import health
from app.core.config import settings

app = FastAPI(title=settings.app_name)

# Tous les endpoints sont regroupés sous le préfixe /api/v1.
api_v1 = APIRouter(prefix="/api/v1")
api_v1.include_router(health.router, tags=["health"])

app.include_router(api_v1)
