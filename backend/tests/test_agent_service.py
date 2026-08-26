"""Tests d'agent_service : la validation FEN doit se faire avant d'exécuter le graphe."""

import asyncio

import pytest

from app.core.fen import InvalidFenError
from app.services import agent_service

FEN_INVALIDE = "pas un fen valide"


def test_fen_invalide_leve_invalid_fen_error_sans_executer_le_graphe(monkeypatch):
    """Un FEN invalide doit lever InvalidFenError sans jamais lancer le graphe."""

    async def graphe_qui_ne_doit_pas_etre_appele(initial_state: dict) -> dict:
        raise AssertionError("agent_graph.ainvoke ne doit pas être appelé pour un FEN invalide")

    monkeypatch.setattr(agent_service.agent_graph, "ainvoke", graphe_qui_ne_doit_pas_etre_appele)

    with pytest.raises(InvalidFenError):
        asyncio.run(agent_service.analyze_position(FEN_INVALIDE))
