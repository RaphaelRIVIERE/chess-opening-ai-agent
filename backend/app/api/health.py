"""Router de santé : vérifie que le backend répond."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/healthcheck", summary="Vérifier l'état du service")
def healthcheck() -> dict[str, str]:
    """Renvoie un statut simple pour confirmer que le service tourne."""
    return {"status": "ok"}
