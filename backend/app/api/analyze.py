"""Router d'analyse : point d'entrée unique de l'agent (graphe LangGraph)."""

from fastapi import APIRouter, HTTPException

from app.core.fen import InvalidFenError
from app.models.agent import AnalyzeResponse
from app.services.agent_service import analyze_position

router = APIRouter()


@router.get("/analyze", summary="Analyser une position")
async def analyze(fen: str) -> AnalyzeResponse:
    """Analyse une position : coups théoriques ou évaluation, contexte et vidéos."""
    try:
        return await analyze_position(fen)
    except InvalidFenError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
