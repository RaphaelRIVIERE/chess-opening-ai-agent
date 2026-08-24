from app.clients.lichess_client import fetch_next_moves
from app.core.fen import validate_fen
from app.models.moves import MovesResponse


async def get_next_moves(fen: str) -> MovesResponse:
    validate_fen(fen)
    data = await fetch_next_moves(fen)
    return MovesResponse(**data)
