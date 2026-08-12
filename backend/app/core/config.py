from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Paramètres de l'application."""

    app_name: str = "chess-opening-agent"
    environment: str = "development"

    lichess_base_url: str = "https://explorer.lichess.ovh"
    lichess_timeout: float = 5.0
    stockfish_path: str = "/usr/games/stockfish"
    stockfish_depth: int = 15


    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
