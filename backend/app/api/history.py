"""Router de l'historique : suivi des ouvertures travaillées par l'utilisateur (MongoDB)."""

from fastapi import APIRouter, HTTPException

from app.core.errors import TrackedOpeningNotFoundError
from app.core.fen import InvalidFenError
from app.models.history import (
    AddOpeningStepRequest,
    CreateTrackedOpeningRequest,
    TrackedOpening,
    TrackedOpeningSummary,
)
from app.services.history_service import (
    delete_tracked_opening,
    get_tracked_opening,
    list_tracked_openings,
    record_step,
    start_tracking,
)

router = APIRouter()


@router.post("/history", status_code=201, summary="Créer un suivi d'ouverture")
async def create_tracked_opening(request: CreateTrackedOpeningRequest) -> TrackedOpening:
    """Commence le suivi d'une nouvelle ouverture, à partir de sa position de départ."""
    try:
        return await start_tracking(request)
    except InvalidFenError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get("/history", summary="Lister les ouvertures suivies")
def get_history() -> list[TrackedOpeningSummary]:
    """Liste les ouvertures suivies par l'utilisateur."""
    return list_tracked_openings()


@router.get("/history/{opening_id}", summary="Récupérer une ouverture suivie")
def get_history_item(opening_id: str) -> TrackedOpening:
    """Récupère une ouverture suivie, avec toutes ses étapes."""
    try:
        return get_tracked_opening(opening_id)
    except TrackedOpeningNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Ouverture suivie introuvable") from exc


@router.post("/history/{opening_id}/steps", summary="Ajouter une étape à une ouverture")
def add_history_step(opening_id: str, request: AddOpeningStepRequest) -> TrackedOpening:
    """Ajoute une étape (coup joué et ce que l'agent a trouvé) à une ouverture suivie."""
    try:
        return record_step(opening_id, request)
    except InvalidFenError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except TrackedOpeningNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Ouverture suivie introuvable") from exc


@router.delete("/history/{opening_id}", status_code=204, summary="Supprimer une ouverture suivie")
def delete_history_item(opening_id: str) -> None:
    """Supprime une ouverture suivie."""
    try:
        delete_tracked_opening(opening_id)
    except TrackedOpeningNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Ouverture suivie introuvable") from exc
