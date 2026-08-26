"""Nœuds du graphe : chacun appelle un service métier et met à jour l'état."""

from app.agent.state import AgentState
from app.core.errors import UpstreamError
from app.services.evaluation_service import evaluate_position
from app.services.moves_service import get_next_moves
from app.services.rag_service import search_opening_context
from app.services.videos_service import get_videos


async def fetch_moves(state: AgentState) -> dict:
    """Cherche les coups théoriques Lichess. Si Lichess est indisponible, on
    laisse la route basculer vers Stockfish plutôt que de faire échouer l'analyse."""
    try:
        moves = await get_next_moves(state["fen"])
    except UpstreamError as exc:
        return {"moves": None, "warnings": [f"Lichess indisponible : {exc}"]}
    opening_name = moves.opening.name if moves.opening else None
    return {"moves": moves, "opening_name": opening_name}


def evaluate(state: AgentState) -> dict:
    """Évalue la position avec Stockfish quand elle est hors théorie."""
    try:
        evaluation = evaluate_position(state["fen"])
    except UpstreamError as exc:
        return {"evaluation": None, "source": "stockfish", "warnings": [str(exc)]}
    return {"evaluation": evaluation, "source": "stockfish"}


def fetch_context(state: AgentState) -> dict:
    """Cherche le contexte Wikichess pour l'ouverture identifiée, si on en a une."""
    opening_name = state.get("opening_name")
    if not opening_name:
        return {"context": None}
    try:
        context = search_opening_context(opening_name)
    except Exception as exc:
        # Milvus n'expose pas d'exception métier dédiée (contrairement à Lichess/YouTube) :
        # on capture large ici pour ne pas faire échouer toute l'analyse pour un enrichissement.
        return {
            "context": None,
            "warnings": [f"Recherche Wikichess indisponible : {exc}"],
        }
    return {"context": context}


async def fetch_videos(state: AgentState) -> dict:
    """Cherche des vidéos YouTube pour l'ouverture identifiée, si on en a une."""
    opening_name = state.get("opening_name")
    if not opening_name:
        return {"videos": None}
    try:
        videos = await get_videos(opening_name)
    except UpstreamError as exc:
        return {"videos": None, "warnings": [f"YouTube indisponible : {exc}"]}
    return {"videos": videos}
