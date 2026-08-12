"""Router de santé : vérifie que le backend répond."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/healthcheck")
def healthcheck() -> dict[str, str]:
    """Renvoie un statut simple pour confirmer que le service tourne."""
    return {"status": "ok"}
