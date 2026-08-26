"""Orchestration de l'agent : exécute le graphe LangGraph pour une position FEN."""

from app.agent.graph import agent_graph
from app.core.fen import validate_fen
from app.models.agent import AnalyzeResponse


async def analyze_position(fen: str) -> AnalyzeResponse:
    """Valide le FEN puis exécute le graphe complet (Lichess/Stockfish + RAG + YouTube)."""
    validate_fen(fen)
    initial_state = {
        "fen": fen,
        "source": "lichess",
        "moves": None,
        "evaluation": None,
        "opening_name": None,
        "context": None,
        "videos": None,
        "warnings": [],
    }
    result = await agent_graph.ainvoke(initial_state)
    return AnalyzeResponse(**result)
