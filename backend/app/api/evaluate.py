"""Router d'évaluation : évalue la position d'échecs."""

from fastapi import APIRouter, HTTPException

from app.core.errors import UpstreamError
from app.core.fen import InvalidFenError
from app.models.evaluation import EvaluationResponse
from app.services.evaluation_service import evaluate_position

router = APIRouter()


@router.get("/evaluate", summary="Évaluer une position")
def evaluate(fen: str) -> EvaluationResponse:
    """Renvoie l'évaluation Stockfish de la position FEN donnée."""
    try:
        return evaluate_position(fen)
    except InvalidFenError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except UpstreamError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
