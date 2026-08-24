import httpx

from app.clients.lichess_client import fetch_next_moves
from app.core.errors import UpstreamError
from app.core.fen import validate_fen
from app.models.moves import MovesResponse


async def get_next_moves(fen: str) -> MovesResponse:
    """Valide le FEN puis renvoie les coups théoriques Lichess pour cette position."""
    validate_fen(fen)
    try:
        data = await fetch_next_moves(fen)
    except httpx.TimeoutException as exc:
        raise UpstreamError("Lichess n'a pas répondu à temps") from exc
    except httpx.HTTPStatusError as exc:
        raise UpstreamError(f"Lichess a répondu {exc.response.status_code}") from exc
    return MovesResponse(**data)
