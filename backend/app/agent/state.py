"""État partagé par les nœuds du graphe LangGraph."""

import operator
from typing import Annotated, TypedDict

from app.models.evaluation import EvaluationResponse
from app.models.moves import MovesResponse
from app.models.rag import VectorSearchResponse
from app.models.videos import VideosResponse


class AgentState(TypedDict):
    """État qui circule entre les nœuds pour une analyse de position donnée."""

    fen: str
    source: str
    moves: MovesResponse | None
    evaluation: EvaluationResponse | None
    opening_name: str | None
    context: VectorSearchResponse | None
    videos: VideosResponse | None
    # reducer nécessaire : fetch_context et fetch_videos écrivent warnings en parallèle
    warnings: Annotated[list[str], operator.add]
