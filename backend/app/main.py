from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import analyze, evaluate, health, history, moves, vector_search, videos
from app.core.config import settings

openapi_tags = [
    {"name": "Santé", "description": "Vérifie que le backend répond."},
    {"name": "Coups", "description": "Coups théoriques d'ouverture, récupérés depuis Lichess."},
    {"name": "Évaluation", "description": "Évaluation Stockfish d'une position hors théorie."},
    {
        "name": "Recherche vectorielle",
        "description": "Recherche de contexte dans la base Wikichess.",
    },
    {"name": "Vidéos", "description": "Vidéos YouTube pertinentes pour une ouverture."},
    {
        "name": "Analyse",
        "description": "Point d'entrée principal de l'agent, qui combine les autres outils.",
    },
    {"name": "Historique", "description": "Suivi des ouvertures travaillées par l'utilisateur."},
]

app = FastAPI(title=settings.app_name, openapi_tags=openapi_tags)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_allowed_origins.split(",")],
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["*"],
)

# Tous les endpoints sont regroupés sous le préfixe /api/v1.
api_v1 = APIRouter(prefix="/api/v1")
api_v1.include_router(health.router, tags=["Santé"])
api_v1.include_router(moves.router, tags=["Coups"])
api_v1.include_router(evaluate.router, tags=["Évaluation"])
api_v1.include_router(vector_search.router, tags=["Recherche vectorielle"])
api_v1.include_router(videos.router, tags=["Vidéos"])
api_v1.include_router(analyze.router, tags=["Analyse"])
api_v1.include_router(history.router, tags=["Historique"])


app.include_router(api_v1)
