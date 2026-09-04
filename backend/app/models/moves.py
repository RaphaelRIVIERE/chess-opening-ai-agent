from pydantic import BaseModel


class Opening(BaseModel):
    eco: str
    name: str


class Player(BaseModel):
    name: str
    rating: int


class Game(BaseModel):
    id: str
    winner: str | None = None
    white: Player
    black: Player
    year: int
    month: str | None = None


class Move(BaseModel):
    uci: str
    san: str
    averageRating: int
    white: int
    draws: int
    black: int
    game: Game | None = None
    opening: Opening | None = None


class MovesResponse(BaseModel):
    white: int
    draws: int
    black: int
    moves: list[Move]
    topGames: list[Game]
    opening: Opening | None = None
