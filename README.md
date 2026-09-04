# Agent IA ouvertures d'échecs (POC FFE)

Un agent qui aide les jeunes joueurs à travailler les ouvertures. À partir d'une position (FEN), il propose les coups théoriques, évalue les positions hors théorie, ajoute du contexte et des vidéos. Il garde aussi en mémoire, dans MongoDB, les ouvertures que l'utilisateur suit : position de départ, coups joués, contexte et vidéos trouvés à chaque étape.

## Structure du dépôt

```
backend/
  app/
    api/ : routers FastAPI, juste la validation et l'appel au service
    services/ : logique métier (Lichess, Stockfish, RAG, YouTube, historique)
    clients/ : un appel externe par client (Lichess, YouTube, Stockfish, Milvus, MongoDB)
    agent/ : le graphe LangGraph (nœuds, routing, state)
    core/ : config, logging, exceptions, utilitaires FEN, constantes RAG
    models/ : schémas Pydantic
  scripts/ : ingestion Wikichess dans Milvus
  data/wikichess/ : articles Wikichess source (une ouverture par fichier)
  tests/ : tests unitaires (pytest)

frontend/
  src/app/
    chessboard/ : échiquier interactif (cm-chessboard + chess.js)
    move-list/ : liste des coups joués
    recommendations/ : coups théoriques, évaluation, contexte, vidéos
    history-panel/ : historique des ouvertures suivies
    agent.ts, history.ts : appels à l'API backend
```

## Démarrage rapide

Prérequis : Docker et Docker Compose.

```bash
# 1. Créer le fichier de config à partir de l'exemple
cp .env.example .env

# 2. Lancer tous les services (backend, Milvus, MongoDB, frontend)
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

## Le graphe LangGraph

Voici comment une position FEN est traitée par l'agent :

```mermaid
flowchart TD
    start([FEN reçu]) --> fetch_moves[fetch_moves : coups théoriques Lichess]

    fetch_moves -- coups théoriques trouvés --> fetch_context
    fetch_moves -- coups théoriques trouvés --> fetch_videos
    fetch_moves -- hors théorie ou Lichess indisponible --> evaluate[evaluate : évaluation Stockfish]

    evaluate --> fetch_context[fetch_context : recherche Wikichess dans Milvus]
    evaluate --> fetch_videos[fetch_videos : recherche vidéos YouTube]

    fetch_context --> fin([Fin])
    fetch_videos --> fin
```

- Le point d'entrée est toujours `fetch_moves`, qui interroge Lichess.
- Si Lichess renvoie des coups théoriques, on part directement enrichir la réponse (pas besoin de Stockfish).
- Sinon, que ce soit parce que la position est hors théorie ou parce que Lichess n'a pas répondu, on bascule vers `evaluate` (Stockfish).
- Dans les deux cas, `fetch_context` (Milvus) et `fetch_videos` (YouTube) s'exécutent en parallèle avant de renvoyer le résultat final.
- Chaque nœud qui appelle un service externe attrape ses propres erreurs (timeout, service indisponible) et les transforme en simple avertissement, plutôt que de faire planter le graphe entier.
- Pas de nœud de synthèse LLM : le graphe renvoie directement une réponse structurée. Le retrieval Milvus et le routing déterministe font office de RAG.

## Pourquoi pas ngx-chessboard

Le sujet de la mission mentionne un échiquier « ngx-chessboard » et fournit un lien vers le paquet npm [`ngx-chess-board`](https://www.npmjs.com/package/ngx-chess-board). C'est bien ce paquet qui a été étudié, mais il n'a pas été retenu :

- son propre dépôt GitHub affiche le badge « build failing » sur son README ;
- il vise Angular 17 alors que le projet est en Angular 22, et n'est plus maintenu (aucun commit depuis février 2024, dernière publication npm en décembre 2023, 15 issues compris entre 2022 à 2025 et 20 pull requests ouvertes jamais traitées) : figer une dépendance abandonnée dans le projet, c'est prendre le risque qu'une faille de sécurité découverte plus tard ne soit jamais corrigée ;
- même en forçant son installation, il ne fonctionne pas : le code n'a jamais été compilé avant d'être publié, l'application n'a donc rien à charger (vérifié avec `npm pack ngx-chess-board@3.0.0 --dry-run`).

Le projet utilise donc [cm-chessboard](https://github.com/shaack/cm-chessboard) pour l'affichage de l'échiquier (léger, maintenu, indépendant de la version d'Angular) avec [chess.js](https://github.com/jhlywa/chess.js) pour gérer les règles et générer le FEN complet. Choix validé avec le mentor avant la mise en place.

## Développement local (sans Docker)

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

uvicorn app.main:app --reload # API sur http://localhost:8000
pytest # tests unitaires
ruff check . && ruff format . # lint + format
```
