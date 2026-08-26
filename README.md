# Agent IA ouvertures d'échecs (POC FFE)

Un agent qui aide les jeunes joueurs à travailler les ouvertures. À partir d'une position (FEN), il propose les coups théoriques, évalue les positions hors théorie, ajoute du contexte et des vidéos, puis synthétise le tout de façon pédagogique.

## Démarrage rapide

Prérequis : Docker et Docker Compose.

```bash
# 1. Créer le fichier de config à partir de l'exemple
cp .env.example .env

# 2. Lancer le backend
docker compose up -d --build

# 3. Vérifier que l'API répond
curl -s http://localhost:8000/api/v1/healthcheck # -> {"status":"ok"}

# Logs et arrêt
docker compose logs -f backend
docker compose down
```

## RAG (Wikichess dans Milvus)

Après le démarrage des services, peupler Milvus avec les articles Wikichess :

```bash
docker compose exec backend python scripts/ingest_wikichess.py
```

À relancer à la main si les fichiers dans data/wikichess changent.

## Développement local (sans Docker)

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

uvicorn app.main:app --reload # API sur http://localhost:8000
pytest # tests unitaires
ruff check . && ruff format . # lint + format
```
