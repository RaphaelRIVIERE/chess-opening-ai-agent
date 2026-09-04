from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

# Le .env est à la racine du dépôt, pas dans backend/.
ENV_FILE = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    """Paramètres de l'application."""

    app_name: str = "chess-opening-agent"
    environment: str = "development"

    lichess_base_url: str = "https://explorer.lichess.org"
    lichess_token: SecretStr | None = None
    lichess_timeout: float = 5.0
    stockfish_path: str = "/usr/games/stockfish"
    stockfish_depth: int = 15

    youtube_base_url: str = "https://www.googleapis.com/youtube/v3"
    youtube_api_key: SecretStr | None = None
    youtube_timeout: float = 5.0

    milvus_host: str
    milvus_port: int
    milvus_timeout: float = 5.0

    mongodb_uri: str
    mongodb_db: str
    mongodb_user: str
    mongodb_password: SecretStr

    # Origines autorisées pour les appels depuis le frontend, séparées par des virgules.
    cors_allowed_origins: str = "http://localhost:4200"

    model_config = SettingsConfigDict(env_file=ENV_FILE, extra="ignore")


settings = Settings()
