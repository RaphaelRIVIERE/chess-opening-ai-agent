"""Logique métier du suivi des ouvertures par l'utilisateur (historique MongoDB)."""

from datetime import UTC, datetime

from bson.errors import InvalidId

from app.clients.mongo_client import (
    append_step,
    delete_opening,
    find_opening,
    insert_opening,
    list_openings,
)
from app.core.errors import TrackedOpeningNotFoundError
from app.core.fen import validate_fen
from app.models.history import (
    AddOpeningStepRequest,
    CreateTrackedOpeningRequest,
    OpeningStep,
    TrackedOpening,
    TrackedOpeningSummary,
)
from app.services.agent_service import analyze_position


async def start_tracking(request: CreateTrackedOpeningRequest) -> TrackedOpening:
    """Commence le suivi d'une ouverture : analyse la position de départ et l'enregistre."""
    result = await analyze_position(request.starting_fen)
    name = request.name or result.opening_name or "Ouverture sans nom"
    now = datetime.now(UTC)
    step = OpeningStep(
        fen=request.starting_fen,
        move_san="",
        source=result.source,
        opening_name=result.opening_name,
        context=result.context,
        videos=result.videos,
    )
    opening_id = insert_opening(
        {
            "name": name,
            "starting_fen": request.starting_fen,
            "steps": [step.model_dump()],
            "created_at": now,
            "updated_at": now,
        }
    )
    return TrackedOpening(
        id=opening_id,
        name=name,
        starting_fen=request.starting_fen,
        steps=[step],
        created_at=now,
        updated_at=now,
    )


def record_step(opening_id: str, request: AddOpeningStepRequest) -> TrackedOpening:
    """Ajoute une étape déjà analysée (côté client) à une ouverture suivie."""
    validate_fen(request.fen)
    step = OpeningStep(**request.model_dump())
    updated_at = datetime.now(UTC)
    try:
        document = append_step(opening_id, step.model_dump(), updated_at)
    except InvalidId as exc:
        raise TrackedOpeningNotFoundError(opening_id) from exc
    if document is None:
        raise TrackedOpeningNotFoundError(opening_id)
    return _to_tracked_opening(document)


def get_tracked_opening(opening_id: str) -> TrackedOpening:
    """Récupère une ouverture suivie par son id, avec toutes ses étapes."""
    try:
        document = find_opening(opening_id)
    except InvalidId as exc:
        raise TrackedOpeningNotFoundError(opening_id) from exc
    if document is None:
        raise TrackedOpeningNotFoundError(opening_id)
    return _to_tracked_opening(document)


def list_tracked_openings() -> list[TrackedOpeningSummary]:
    """Liste les ouvertures suivies, en version allégée pour l'affichage en liste."""
    return [
        TrackedOpeningSummary(
            id=str(document["_id"]),
            name=document["name"],
            starting_fen=document["starting_fen"],
            steps_count=len(document["steps"]),
            created_at=document["created_at"],
            updated_at=document["updated_at"],
        )
        for document in list_openings()
    ]


def delete_tracked_opening(opening_id: str) -> None:
    """Supprime une ouverture suivie par son id."""
    try:
        deleted = delete_opening(opening_id)
    except InvalidId as exc:
        raise TrackedOpeningNotFoundError(opening_id) from exc
    if not deleted:
        raise TrackedOpeningNotFoundError(opening_id)


def _to_tracked_opening(document: dict) -> TrackedOpening:
    """Convertit un document Mongo en TrackedOpening."""
    return TrackedOpening(
        id=str(document["_id"]),
        name=document["name"],
        starting_fen=document["starting_fen"],
        steps=document["steps"],
        created_at=document["created_at"],
        updated_at=document["updated_at"],
    )
