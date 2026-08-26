"""Graphe LangGraph de l'agent : Lichess, sinon Stockfish, puis enrichissement RAG et YouTube."""

from langgraph.graph import END, StateGraph

from app.agent.nodes import evaluate, fetch_context, fetch_moves, fetch_videos
from app.agent.state import AgentState


def _route_after_moves(state: AgentState) -> list[str]:
    """Coups théoriques trouvés -> enrichissement direct. Sinon -> Stockfish."""
    moves = state.get("moves")
    if moves and moves.moves:
        return ["fetch_context", "fetch_videos"]
    return ["evaluate"]


def build_graph():
    """Construit et compile le graphe de l'agent."""
    graph = StateGraph(AgentState)
    graph.add_node("fetch_moves", fetch_moves)
    graph.add_node("evaluate", evaluate)
    graph.add_node("fetch_context", fetch_context)
    graph.add_node("fetch_videos", fetch_videos)

    graph.set_entry_point("fetch_moves")
    graph.add_conditional_edges("fetch_moves", _route_after_moves)
    graph.add_edge("evaluate", "fetch_context")
    graph.add_edge("evaluate", "fetch_videos")
    graph.add_edge("fetch_context", END)
    graph.add_edge("fetch_videos", END)

    return graph.compile()


agent_graph = build_graph()
