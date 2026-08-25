"""Ingestion des articles Wikichess dans Milvus, pour la recherche RAG.

Usage : python scripts/ingest_wikichess.py (à lancer à la main, pas au démarrage du conteneur).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pymilvus import DataType, MilvusClient
from sentence_transformers import SentenceTransformer

from app.core.config import settings

DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "wikichess"
COLLECTION_NAME = "wikichess_openings"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
EMBEDDING_DIM = 384


def _parse_article(path: Path) -> tuple[str, list[str]]:
    """Lit un fichier Wikichess et sépare le nom de l'ouverture des paragraphes.

    Format attendu : une ligne "Source : <url>", puis le titre de l'ouverture, puis les paragraphes, chaque bloc étant séparé par une ligne vide.
    """
    blocks = [b.strip() for b in path.read_text(encoding="utf-8").split("\n\n") if b.strip()]
    opening_name = blocks[1] if len(blocks) > 1 else path.stem
    paragraphs = blocks[2:]
    return opening_name, paragraphs


def _load_chunks() -> tuple[list[str], list[str]]:
    """Charge tous les articles Wikichess et les découpe en chunks.

    Chunking par paragraphe : les articles sont courts, donc un chunk correspond à un paragraphe.
    Pas besoin d'un découpage à taille fixe avec chevauchement vu le faible volume.
    """
    texts: list[str] = []
    opening_names: list[str] = []
    for path in sorted(DATA_DIR.glob("*.txt")):
        opening_name, paragraphs = _parse_article(path)
        for paragraph in paragraphs:
            texts.append(paragraph)
            opening_names.append(opening_name)
    return texts, opening_names


def _create_collection(client: MilvusClient) -> None:
    """Crée (ou recrée) la collection Milvus pour les chunks Wikichess."""
    if client.has_collection(COLLECTION_NAME):
        client.drop_collection(COLLECTION_NAME)

    schema = client.create_schema(auto_id=True, enable_dynamic_field=False)
    schema.add_field("id", DataType.INT64, is_primary=True)
    schema.add_field("embedding", DataType.FLOAT_VECTOR, dim=EMBEDDING_DIM)
    schema.add_field("text", DataType.VARCHAR, max_length=2000)
    schema.add_field("opening_name", DataType.VARCHAR, max_length=200)

    index_params = client.prepare_index_params()
    index_params.add_index(field_name="embedding", index_type="AUTOINDEX", metric_type="COSINE")

    client.create_collection(
        collection_name=COLLECTION_NAME, schema=schema, index_params=index_params
    )


def main() -> None:
    texts, opening_names = _load_chunks()
    print(f"{len(texts)} chunks trouvés dans {DATA_DIR}")

    print(f"Chargement du modèle d'embeddings {EMBEDDING_MODEL}...")
    model = SentenceTransformer(EMBEDDING_MODEL)
    embeddings = model.encode(texts, show_progress_bar=True, normalize_embeddings=True)

    client = MilvusClient(uri=f"http://{settings.milvus_host}:{settings.milvus_port}")
    _create_collection(client)

    rows = [
        {"embedding": embedding.tolist(), "text": text, "opening_name": opening_name}
        for embedding, text, opening_name in zip(embeddings, texts, opening_names)
    ]
    client.insert(collection_name=COLLECTION_NAME, data=rows)
    client.flush(collection_name=COLLECTION_NAME)
    print(f"{len(rows)} chunks insérés dans la collection '{COLLECTION_NAME}'")


if __name__ == "__main__":
    main()
