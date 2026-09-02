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
