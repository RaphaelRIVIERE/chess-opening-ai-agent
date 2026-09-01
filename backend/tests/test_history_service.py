"""Tests de history_service : suivi, ajout d'étape, lecture, liste, suppression."""

import asyncio
from datetime import UTC, datetime

import pytest
from bson.errors import InvalidId

from app.core.errors import TrackedOpeningNotFoundError
from app.core.fen import InvalidFenError
from app.models.agent import AnalyzeResponse
from app.models.history import AddOpeningStepRequest, CreateTrackedOpeningRequest
from app.services import history_service

OPENING_ID = "507f1f77bcf86cd799439011"
FEN_DEPART = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"
FEN_INVALIDE = "pas un fen valide"

DOCUMENT_MONGO = {
    "_id": OPENING_ID,
    "name": "Défense sicilienne",
    "starting_fen": FEN_DEPART,
    "steps": [],
    "created_at": datetime.now(UTC),
    "updated_at": datetime.now(UTC),
}


def test_start_tracking_utilise_le_nom_donne(monkeypatch):
    """Quand un nom est fourni dans la requête, il est utilisé tel quel."""

    async def analyze_qui_reussit(fen: str) -> AnalyzeResponse:
        return AnalyzeResponse(fen=fen, source="lichess", opening_name="Ouverture italienne")

    monkeypatch.setattr(history_service, "analyze_position", analyze_qui_reussit)
    monkeypatch.setattr(history_service, "insert_opening", lambda doc: OPENING_ID)

    request = CreateTrackedOpeningRequest(starting_fen=FEN_DEPART, name="Mon suivi")
    resultat = asyncio.run(history_service.start_tracking(request))

    assert resultat.id == OPENING_ID
    assert resultat.name == "Mon suivi"
    assert len(resultat.steps) == 1


def test_start_tracking_repli_sur_le_nom_de_l_ouverture(monkeypatch):
    """Sans nom fourni, on retombe sur le nom trouvé par l'analyse, sinon un nom générique."""

    async def analyze_sans_nom(fen: str) -> AnalyzeResponse:
        return AnalyzeResponse(fen=fen, source="stockfish", opening_name=None)

    monkeypatch.setattr(history_service, "analyze_position", analyze_sans_nom)
    monkeypatch.setattr(history_service, "insert_opening", lambda doc: OPENING_ID)

    request = CreateTrackedOpeningRequest(starting_fen=FEN_DEPART, name=None)
    resultat = asyncio.run(history_service.start_tracking(request))

    assert resultat.name == "Ouverture sans nom"


def test_record_step_ajoute_une_etape(monkeypatch):
    """Avec un FEN valide, l'étape est ajoutée et le document à jour est renvoyé."""

    def append_qui_reussit(opening_id, step, updated_at):
        return DOCUMENT_MONGO

    monkeypatch.setattr(history_service, "append_step", append_qui_reussit)

    request = AddOpeningStepRequest(fen=FEN_DEPART, move_san="e4", source="lichess")
    resultat = history_service.record_step(OPENING_ID, request)

    assert resultat.id == OPENING_ID
    assert resultat.name == "Défense sicilienne"


def test_record_step_fen_invalide_leve_sans_appeler_mongo(monkeypatch):
    """Un FEN invalide doit lever InvalidFenError sans jamais appeler Mongo."""

    def append_qui_ne_doit_pas_etre_appele(opening_id, step, updated_at):
        raise AssertionError("append_step ne doit pas être appelé pour un FEN invalide")

    monkeypatch.setattr(history_service, "append_step", append_qui_ne_doit_pas_etre_appele)

    request = AddOpeningStepRequest(fen=FEN_INVALIDE, move_san="e4", source="lichess")
    with pytest.raises(InvalidFenError):
        history_service.record_step(OPENING_ID, request)


def test_get_tracked_opening_absente_leve_not_found(monkeypatch):
    """Si aucun document ne correspond à l'id, on lève TrackedOpeningNotFoundError."""
    monkeypatch.setattr(history_service, "find_opening", lambda opening_id: None)

    with pytest.raises(TrackedOpeningNotFoundError):
        history_service.get_tracked_opening(OPENING_ID)


def test_list_tracked_openings_renvoie_le_resume(monkeypatch):
    """La liste renvoie un résumé par ouverture, avec le nombre d'étapes."""
    monkeypatch.setattr(history_service, "list_openings", lambda: [DOCUMENT_MONGO])

    resultat = history_service.list_tracked_openings()

    assert len(resultat) == 1
    assert resultat[0].id == OPENING_ID
    assert resultat[0].steps_count == 0


def test_suppression_ok(monkeypatch):
    """Si le document existe, delete_tracked_opening ne lève rien."""
    monkeypatch.setattr(history_service, "delete_opening", lambda opening_id: True)

    history_service.delete_tracked_opening(OPENING_ID)


def test_suppression_ouverture_absente_leve_not_found(monkeypatch):
    """Si aucun document n'a été supprimé, on lève TrackedOpeningNotFoundError."""
    monkeypatch.setattr(history_service, "delete_opening", lambda opening_id: False)

    with pytest.raises(TrackedOpeningNotFoundError):
        history_service.delete_tracked_opening(OPENING_ID)


def test_suppression_id_invalide_leve_not_found(monkeypatch):
    """Un id mal formé (InvalidId côté Mongo) doit aussi devenir TrackedOpeningNotFoundError."""

    def delete_qui_leve(opening_id: str) -> bool:
        raise InvalidId("id invalide")

    monkeypatch.setattr(history_service, "delete_opening", delete_qui_leve)

    with pytest.raises(TrackedOpeningNotFoundError):
        history_service.delete_tracked_opening("pas-un-id")
