from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import analyze, evaluate, health, history, moves, vector_search, videos
from app.core.config import settings

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_allowed_origins.split(",")],
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["*"],
)

# Tous les endpoints sont regroupés sous le préfixe /api/v1.
api_v1 = APIRouter(prefix="/api/v1")
api_v1.include_router(health.router, tags=["health"])
api_v1.include_router(moves.router, tags=["moves"])
api_v1.include_router(evaluate.router, tags=["evaluate"])
api_v1.include_router(vector_search.router, tags=["vector-search"])
api_v1.include_router(videos.router, tags=["videos"])
api_v1.include_router(analyze.router, tags=["analyze"])
api_v1.include_router(history.router, tags=["history"])


app.include_router(api_v1)
