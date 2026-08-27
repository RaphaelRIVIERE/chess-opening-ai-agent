# Agent IA ouvertures d'échecs (POC FFE)

Un agent qui aide les jeunes joueurs à travailler les ouvertures. À partir d'une position (FEN), il propose les coups théoriques, évalue les positions hors théorie, ajoute du contexte et des vidéos, puis synthétise le tout de façon pédagogique.

## Démarrage rapide

Prérequis : Docker et Docker Compose.

```bash
# 1. Créer le fichier de config à partir de l'exemple
cp .env.example .env

# 2. Lancer tous les services (backend, Milvus, frontend)
docker compose up -d --build

# 3. Vérifier que l'API répond
curl -s http://localhost:8000/api/v1/healthcheck # -> {"status":"ok"}

# 4. Ouvrir l'interface
# http://localhost:4200

# Logs et arrêt
docker compose logs -f backend
docker compose down
```

## Positions de démo

Quelques FEN à tester dans l'échiquier pour montrer les différents cas de figure :

- Position de départ (coups théoriques Lichess) : `rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1`
- Défense sicilienne (toujours en théorie, contexte Wikichess riche) : `rnbqkbnr/pp1ppppp/8/2p5/4P3/8/PPPP1PPP/RNBQKBNR w KQkq c6 0 2`
- Position hors théorie (bascule sur l'évaluation Stockfish) : jouer sur l'échiquier quelques coups rares à la suite (par exemple des coups de pions sur les bords), Lichess ne les répertorie pas et l'agent bascule sur Stockfish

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
