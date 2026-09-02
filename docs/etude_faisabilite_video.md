# Étude de faisabilité du système d'analyse vidéo

Plan envisagé pour cette étude :

1. Contexte et objectif
2. Fonctionnement du système envisagé (pipeline complet)
3. Bénéfices attendus et chiffrés
4. Limites techniques et limites business
5. Architecture MCP (+ schéma)
6. Coûts (développement, infra, opex)
7. Alternatives
8. Roadmap de développement

## Contexte et objectif

Aujourd'hui, l'agent recherche déjà des vidéos YouTube pertinentes pour une ouverture donnée. Le problème, c'est que la recherche se fait par mots clés sur le titre de la vidéo, donc elle renvoie une vidéo entière, parfois longue de 30 ou 40 minutes. Un jeune joueur qui vient de jouer un coup précis doit chercher lui même le bon passage, ce qui casse l'usage pendant une session d'entraînement.

L'idée du système d'analyse vidéo, c'est de passer d'une recherche par vidéo à une recherche par position. En extrayant les frames des vidéos du catalogue et en convertissant chaque échiquier détecté en FEN, on peut retrouver la position exacte jouée par l'utilisateur dans une vidéo, et lui proposer directement le lien avec le timestamp qui correspond.

Pour ce POC de faisabilité, le périmètre visé est un catalogue restreint et curé de vidéos (quelques chaînes ou vidéos pédagogiques identifiées à l'avance), pas l'ensemble des vidéos YouTube publiques. Traiter tout YouTube n'est pas réaliste en coût de traitement, et un catalogue curé garantit aussi une meilleure qualité de contenu pour de jeunes joueurs.

## Fonctionnement du système envisagé

Le système fonctionne en deux phases : une phase d'indexation, qui tourne une fois par vidéo ajoutée au catalogue, et une phase de recherche, qui se déclenche quand l'utilisateur atteint une position pendant sa session avec l'agent.

**Phase d'indexation**

1. Constitution du catalogue : les vidéos pédagogiques retenues (quelques chaînes identifiées à l'avance) sont ajoutées au système.
2. Extraction des frames : chaque vidéo est découpée en images à intervalle régulier.
3. Détection et conversion en FEN : chaque frame est analysée pour repérer un échiquier, et la position détectée est convertie en notation FEN grâce à un modèle de vision.
4. Enregistrement : chaque position détectée est stockée avec la vidéo d'origine et le timestamp correspondant.

**Phase de recherche**

Quand l'agent traite une position pour un utilisateur, il interroge ce catalogue indexé pour voir si cette position exacte a déjà été détectée dans une vidéo. Si c'est le cas, il renvoie le lien de la vidéo avec le timestamp précis, au lieu de renvoyer la vidéo entière.

Cette recherche par position est pensée pour être exposée comme un outil que l'agent peut appeler, via un serveur MCP. Le détail de cette architecture est présenté plus loin dans le document.

## Bénéfices attendus et chiffrés

Le bénéfice principal du système, c'est le temps gagné pour retrouver le bon passage dans une vidéo.

Aujourd'hui, l'agent renvoie une vidéo entière (souvent 30 à 40 minutes) et l'utilisateur doit chercher lui même le moment où son coup est expliqué. Avec le système d'analyse vidéo, il reçoit directement le lien avec le timestamp exact.

Le système n'étant pas développé, il n'y a pas encore de mesure réelle. À titre d'estimation : sur une vidéo de 35 minutes, si la position recherchée apparaît vers la 15e minute, l'utilisateur passe d'une recherche manuelle de plusieurs minutes à un accès direct en quelques secondes. Ces chiffres sont des hypothèses de travail, à affiner une fois un premier catalogue de vidéos indexé.

Bénéfice secondaire, moins mesurable pour l'instant : un accès plus précis et plus rapide au bon contenu devrait aussi rendre les sessions d'entraînement plus fluides et limiter le risque que le jeune joueur abandonne une vidéo trop longue.

## Limites techniques et limites business

**Limites techniques**

- La détection d'échiquier et la conversion en FEN ne sont pas parfaites : l'angle de la caméra, la qualité de la vidéo ou des annotations affichées à l'écran (flèches, cercles) peuvent fausser la lecture de la position.
- Le découpage en frames a un coût de calcul qui augmente avec la taille du catalogue.
- L'intervalle choisi entre deux frames est un compromis : trop large, on risque de rater une position jouée rapidement, trop fin, le traitement coûte plus cher.
- Le système ne fonctionne que sur les vidéos où l'échiquier est visible à l'écran : il ne peut rien pour les vidéos en voix off ou en analyse purement textuelle.

**Limites business**

- Le coût de traitement impose de rester sur un catalogue restreint et curé, pas sur l'ensemble de YouTube.
- Ce catalogue dépend de la disponibilité des vidéos sur YouTube : une vidéo retirée ou rendue privée casse les liens indexés.
- Ajouter de nouvelles vidéos et vérifier leur qualité demande un travail humain régulier. Le système ne s'entretient pas tout seul.

## Architecture MCP (+ schéma)

La recherche par position est exposée comme un outil MCP, que l'agent LangGraph peut appeler au même titre que les autres outils (Lichess, Stockfish, YouTube).

Le serveur MCP ne fait qu'une chose : recevoir un FEN et renvoyer les vidéos et timestamps où cette position a été détectée. L'indexation des vidéos (extraction des frames, détection d'échiquier, conversion en FEN) reste un pipeline à part, qui tourne en amont et alimente la base consultée par le serveur MCP.

Cette base d'index est une collection simple (FEN, vidéo, timestamp), pensée pour une recherche par égalité sur le FEN. Elle est distincte de Milvus, qui reste dédié au RAG textuel sur Wikichess.

Côté graphe, le nœud qui gère aujourd'hui la recherche YouTube par mots clés interroge d'abord ce serveur MCP. S'il trouve la position, il renvoie le lien avec le timestamp. Sinon, il retombe sur la recherche par mots clés actuelle.

Schéma simplifié :

```
Indexation (hors ligne, une fois par vidéo)
Catalogue de vidéos -> extraction de frames -> détection + FEN -> base d'index (FEN, vidéo, timestamp)

Recherche (à chaque session utilisateur)
Agent LangGraph -> serveur MCP -> base d'index -> lien vidéo + timestamp (ou rien trouvé)
```

## Coûts (développement, infra, opex)

Le système n'étant pas développé, ces coûts sont des ordres de grandeur à affiner, pas des montants précis.

**Développement**

À chiffrer en jours de travail pour chaque brique : pipeline d'extraction et de détection des frames, base d'index, serveur MCP, intégration au nœud YouTube du graphe.

**Infra**

Trois postes à estimer : stockage des frames (et éventuellement des vidéos téléchargées), calcul pour l'extraction et la détection d'échiquier (le coût dépend du modèle de vision retenu), hébergement de la base d'index (probablement faible vu que c'est une collection simple).

**Opex**

Deux coûts récurrents une fois le système en production : le traitement des nouvelles vidéos ajoutées au catalogue, et le travail humain de curation du catalogue (déjà mentionné dans les limites business).

## Alternatives

**Statu quo : recherche par mots clés**

C'est la solution déjà en place. Elle ne coûte rien de plus à développer, mais elle renvoie une vidéo entière et laisse l'utilisateur chercher le bon passage lui même, ce qui est justement le problème que ce système cherche à résoudre.

**Sous titres ou minutage manuel**

Certaines vidéos pédagogiques ont déjà un minutage dans leur description, ou des sous titres exploitables. S'appuyer dessus serait beaucoup moins cher que d'extraire des frames et de faire tourner un modèle de vision. La limite, c'est que ça ne marche que pour les vidéos qui ont ce minutage, et ça ne donne pas la précision d'une détection position par position. Cette piste n'est pas forcément à exclure : elle pourrait venir en complément de la vision, à moindre coût, plutôt qu'être écartée définitivement.

**Service ou API tierce de reconnaissance d'échiquier**

Plutôt que de développer et entraîner un modèle de vision en interne, on pourrait s'appuyer sur un service existant de détection d'échiquier à partir d'image. Ça éviterait le travail de développement du modèle, mais ça ajoute une dépendance externe, un coût d'appel par frame traitée, et il faudrait vérifier la qualité de détection sur des vidéos réelles avant de s'y fier.

## Roadmap de développement

1. Constitution d'un catalogue pilote : quelques vidéos pédagogiques choisies pour tester le pipeline sur un périmètre restreint.
2. Pipeline d'extraction et de détection : extraction des frames, détection d'échiquier et conversion en FEN, sur le catalogue pilote.
3. Base d'index et serveur MCP : mise en place de la collection FEN, vidéo, timestamp et de l'outil MCP qui l'interroge.
4. Intégration au graphe : branchement du serveur MCP au nœud YouTube existant, avec repli sur la recherche par mots clés si rien n'est trouvé.
5. Validation sur le catalogue pilote : vérification de la qualité de détection et de la pertinence des résultats avant d'élargir.
6. Élargissement progressif du catalogue, une fois le pipeline validé.
