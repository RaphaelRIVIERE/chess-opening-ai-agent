"""Accès à MongoDB pour l'historique des ouvertures suivies par l'utilisateur."""

from datetime import datetime

from bson import ObjectId
from pymongo import MongoClient, ReturnDocument
from pymongo.collection import Collection

from app.core.config import settings

COLLECTION_NAME = "tracked_openings"

# Connexion MongoDB créée à la première utilisation, pas à l'import du module :
# ça évite de dépendre de MongoDB juste pour lancer les tests.
_client: MongoClient | None = None


def _get_collection() -> Collection:
    """Retourne la collection des ouvertures suivies, en connectant au besoin."""
    global _client
    if _client is None:
        _client = MongoClient(
            settings.mongodb_uri,
            username=settings.mongodb_user,
            password=settings.mongodb_password.get_secret_value(),
        )
    return _client[settings.mongodb_db][COLLECTION_NAME]


def insert_opening(opening: dict) -> str:
    """Enregistre une nouvelle ouverture suivie et renvoie son id."""
    result = _get_collection().insert_one(opening)
    return str(result.inserted_id)


def find_opening(opening_id: str) -> dict | None:
    """Cherche une ouverture suivie par son id."""
    return _get_collection().find_one({"_id": ObjectId(opening_id)})


def list_openings() -> list[dict]:
    """Liste toutes les ouvertures suivies, les plus récemment mises à jour d'abord."""
    return list(_get_collection().find().sort("updated_at", -1))


def append_step(opening_id: str, step: dict, updated_at: datetime) -> dict | None:
    """Ajoute une étape à une ouverture suivie et renvoie le document à jour, ou None si absente."""
    return _get_collection().find_one_and_update(
        {"_id": ObjectId(opening_id)},
        {"$push": {"steps": step}, "$set": {"updated_at": updated_at}},
        return_document=ReturnDocument.AFTER,
    )


def delete_opening(opening_id: str) -> bool:
    """Supprime une ouverture suivie. Renvoie True si un document a bien été supprimé."""
    result = _get_collection().delete_one({"_id": ObjectId(opening_id)})
    return result.deleted_count > 0
