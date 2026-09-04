# Étude de faisabilité du système d'analyse vidéo

Plan envisagé pour cette étude :

1. [Contexte et objectif](#contexte-et-objectif)
2. [Fonctionnement du système envisagé](#fonctionnement-du-système-envisagé)
3. [Bénéfices attendus et chiffrés](#bénéfices-attendus-et-chiffrés)
4. [Limites techniques et limites business](#limites-techniques-et-limites-business)
5. [Architecture MCP](#architecture-mcp)
6. [Coûts](#coûts-développement-infra-opex)
7. [Alternatives](#alternatives)
8. [Roadmap de développement](#roadmap-de-développement)

## Contexte et objectif

Aujourd'hui, l'agent recherche déjà des vidéos YouTube pertinentes pour une ouverture donnée. Le problème, c'est que la recherche se fait par mots clés sur le titre de la vidéo, donc elle renvoie une vidéo entière, parfois longue de 30 ou 40 minutes. Un jeune joueur qui vient de jouer un coup précis doit chercher lui même le bon passage, ce qui casse l'usage pendant une session d'entraînement.

L'idée du système d'analyse vidéo, c'est de passer d'une recherche par vidéo à une recherche par position. En extrayant les frames des vidéos du catalogue et en convertissant chaque échiquier détecté en FEN, on peut retrouver la position exacte jouée par l'utilisateur dans une vidéo, et lui proposer directement le lien avec le timestamp qui correspond. La valeur ajoutée par rapport à la recherche par mots clés, c'est donc la précision : on ne dit plus juste "voici une vidéo sur la Sicilienne", on dit "voici la minute où ce coup précis est expliqué".

Pour ce POC de faisabilité, le périmètre visé est un catalogue restreint et curé de vidéos (quelques chaînes ou vidéos pédagogiques identifiées à l'avance), pas l'ensemble des vidéos YouTube publiques. Traiter tout YouTube n'est pas réaliste en coût de traitement, et un catalogue curé garantit aussi une meilleure qualité de contenu pour de jeunes joueurs.

## Fonctionnement du système envisagé

Le système fonctionne en deux phases : une phase d'indexation, qui tourne une fois par vidéo ajoutée au catalogue, et une phase de recherche, qui se déclenche quand l'utilisateur atteint une position pendant sa session avec l'agent.

**Phase d'indexation**

1. Constitution du catalogue : les vidéos pédagogiques retenues (quelques chaînes identifiées à l'avance) sont ajoutées au système.
2. Extraction des frames : chaque vidéo est découpée en images à intervalle régulier.
3. Détection et conversion en FEN : chaque frame est analysée pour repérer un échiquier, et la position détectée est convertie en notation FEN grâce à un modèle de vision.
4. Enregistrement : chaque position détectée est stockée avec la vidéo d'origine et le timestamp correspondant.

Comme hypothèse de travail, l'extraction se fait à raison d'une frame toutes les 2 secondes. C'est un compromis à ajuster : un intervalle plus court capture mieux les positions jouées rapidement à l'écran, mais augmente le volume de frames à traiter, donc le coût de stockage et de calcul (voir la section Coûts). Un intervalle plus long réduit ce coût mais risque de rater une position. Cette valeur est une base de départ, à affiner une fois testée sur le catalogue pilote.

**Phase de recherche**

Quand l'agent traite une position pour un utilisateur, il interroge ce catalogue indexé pour voir si cette position exacte a déjà été détectée dans une vidéo. Si c'est le cas, il renvoie le lien de la vidéo avec le timestamp précis, au lieu de renvoyer la vidéo entière. Si aucune position correspondante n'est trouvée dans la base d'index, le système retombe sur la recherche par mots clés existante. Ce comportement de repli est détaillé dans la section Architecture MCP.

Cette recherche par position est pensée pour être exposée comme un outil que l'agent peut appeler, via un serveur MCP. Le détail de cette architecture est présenté plus loin dans le document.

## Bénéfices attendus et chiffrés

Le bénéfice principal du système, c'est le temps gagné pour retrouver le bon passage dans une vidéo.

Aujourd'hui, l'agent renvoie une vidéo entière (souvent 30 à 40 minutes) et l'utilisateur doit chercher lui même le moment où son coup est expliqué. Avec le système d'analyse vidéo, il reçoit directement le lien avec le timestamp exact.

Le système n'étant pas encore développé, nous n'avons pas encore de mesures réelles. Pour l'instant, ce sont donc des estimations. Par exemple, sur une vidéo de 35 minutes, si la position recherchée se trouve vers la 15e minute, l'utilisateur passerait d'une recherche manuelle de 2 à 15 minutes à un accès direct en quelques secondes. Ces chiffres devront être vérifiés une fois le premier catalogue de vidéos indexé.

Pour ce POC, le catalogue de vidéos resterait volontairement limité à quelques chaînes sélectionnées à l'avance, probablement sur les mêmes ouvertures déjà ciblées par le RAG Wikichess (Italienne, Espagnole, Sicilienne...). La couverture reste malgré tout partielle par construction : même en visant les ouvertures les plus populaires, seules les positions qui apparaissent réellement dans une vidéo indexée peuvent être retrouvées. Contrairement au temps gagné par utilisation, cette couverture ne peut pas être chiffrée à ce stade : connaître les ouvertures ciblées ne dit rien sur la chance qu'une position précise soit montrée dans une vidéo du catalogue. Avancer un pourcentage serait arbitraire plutôt qu'une vraie hypothèse de travail. Cette couverture deviendra mesurable une fois le catalogue pilote constitué, ce qui correspond justement à l'étape de validation prévue dans la roadmap.

La couverture pourra augmenter à mesure que le catalogue s'agrandira, mais elle ne sera jamais complète tant que le catalogue reste limité plutôt qu'exhaustif.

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
- Télécharger et traiter en masse des vidéos YouTube pour en extraire des images pose aussi une question concernant les conditions d'utilisation de la plateforme. Même si une vidéo est toujours en ligne, son téléchargement et son traitement automatisé peuvent être limités par certaines règles. Ce point devra être vérifié avant de mettre en place un véritable système de traitement.

## Architecture MCP

La recherche par position est exposée comme un outil MCP, que l'agent LangGraph peut appeler au même titre que les autres outils (Lichess, Stockfish, YouTube).

Le serveur MCP tournerait comme un service séparé dans docker-compose, plutôt qu'un module intégré au backend existant. Ce choix s'explique par les dépendances lourdes du pipeline vidéo (OpenCV, modèle de vision), qu'il vaut mieux isoler du backend principal.

Le serveur MCP ne fait qu'une chose : recevoir un FEN et renvoyer les vidéos et timestamps où cette position a été détectée. L'indexation des vidéos (extraction des frames, détection d'échiquier, conversion en FEN) reste un pipeline à part, qui tourne en amont et alimente la base consultée par le serveur MCP.

Cette base d'index est une collection simple (FEN, vidéo, timestamp), pensée pour une recherche par égalité sur le FEN. Elle est distincte de Milvus, qui reste dédié au RAG textuel sur Wikichess.

Côté graphe, le nœud qui gère aujourd'hui la recherche YouTube par mots clés interroge d'abord ce serveur MCP. S'il trouve la position, il renvoie le lien avec le timestamp. Sinon, il retombe sur la recherche par mots clés actuelle.

Schéma simplifié :

```mermaid
flowchart TD
    subgraph "Indexation hors ligne, à l'ajout d'une vidéo"
        A[Catalogue de vidéos] --> B[Extraction de frames]
        B --> C[Détection et conversion en FEN]
        C --> D[Base d'index : FEN, vidéo, timestamp]
    end

    subgraph "Recherche, à chaque session utilisateur"
        E[Agent LangGraph] --> F[Serveur MCP]
        F --> D
        D --> G[Lien vidéo et timestamp, ou rien trouvé]
    end
```

## Coûts (développement, infra, opex)

Le système n'étant pas développé, ces coûts sont des ordres de grandeur à affiner, pas des montants précis.

**Développement**

À titre d'ordre de grandeur, pas un chiffrage précis : le pipeline d'extraction et de détection des frames (OpenCV et modèle de vision) est la brique la plus lourde, entre 5 et 10 jours de travail. La base d'index et le serveur MCP sont plus simples, entre 1 et 2 jours chacun. L'intégration au nœud YouTube du graphe (appel au serveur MCP puis repli sur la recherche par mots clés) ajoute environ 1 jour. Au total, environ 10 à 15 jours de développement pour un premier pipeline fonctionnel sur le catalogue pilote.

**Infra**

Le stockage des frames dépend directement du rythme d'extraction retenu en hypothèse (une frame toutes les 2 secondes, voir Fonctionnement du système envisagé). Pour une vidéo de 35 minutes, ça représente environ 1000 frames, soit de l'ordre de 100 à 200 Mo par vidéo une fois compressée. Sur un catalogue pilote d'une trentaine de vidéos, le stockage total resterait de l'ordre de quelques gigaoctets, donc un coût de quelques euros par mois sur un stockage cloud classique.

Le calcul pour l'extraction et la détection d'échiquier dépend surtout du modèle de vision retenu : un modèle léger tournerait sur CPU standard, pour un coût faible et ponctuel (traitement du catalogue en quelques heures). Un modèle plus lourd demanderait du calcul GPU, de l'ordre de quelques dizaines d'euros pour traiter le catalogue pilote sur une instance cloud à la demande.

L'hébergement de la base d'index reste faible, de l'ordre de quelques euros par mois, vu que c'est une collection simple.

**Opex**

Le traitement d'une nouvelle vidéo ajoutée au catalogue prend de quelques minutes à quelques heures de calcul selon le modèle retenu, un coût marginal une fois le pipeline en place. Le travail humain de curation du catalogue (vérifier la qualité des vidéos, en ajouter de nouvelles) représenterait de l'ordre de 2 à 4 heures par mois.

## Alternatives

**Statu quo : recherche par mots clés**

C'est la solution déjà en place. Elle ne coûte rien de plus à développer, mais elle renvoie une vidéo entière et laisse l'utilisateur chercher le bon passage lui même, ce qui est justement le problème que ce système cherche à résoudre.

**Sous titres ou minutage manuel**

Certaines vidéos pédagogiques ont déjà un minutage dans leur description. C'est du texte structuré, facile et peu coûteux à exploiter : pas besoin d'extraire des frames ni de faire tourner un modèle de vision. La limite, c'est que ça ne marche que pour les vidéos qui ont ce minutage, et ça ne donne pas la précision d'une détection position par position.

Les sous titres, eux, sont à nuancer différemment. La plupart du temps, ce sont des transcriptions du commentaire parlé, pas de la notation d'échecs. En extraire des positions demanderait un traitement de langage naturel sur du commentaire, ce qui n'est pas forcément plus simple que la détection visuelle. Cette piste ne serait intéressante que pour des vidéos avec des sous titres qui indiquent explicitement les coups joués, ce qui reste rare.

Cette piste n'est pas forcément à exclure : le minutage pourrait venir en complément de la vision, à moindre coût, plutôt qu'être écarté définitivement.

**Service ou API tierce de reconnaissance d'échiquier**

Plutôt que de développer et entraîner un modèle de vision en interne, on pourrait s'appuyer sur un service existant de détection d'échiquier à partir d'image. Ça éviterait le travail de développement du modèle, mais ça ajoute une dépendance externe, un coût d'appel par frame traitée, et il faudrait vérifier la qualité de détection sur des vidéos réelles avant de s'y fier.

## Roadmap de développement

1. Constitution d'un catalogue pilote : quelques vidéos pédagogiques choisies pour tester le pipeline sur un périmètre restreint.
2. Validation rapide sur le minutage existant : pour les vidéos du catalogue pilote qui ont déjà un minutage dans leur description, tester le lien direct entre position et minutage, sans passer par la vision, pour valider l'usage à moindre coût avant d'investir davantage.
3. Décision entre modèle interne et service tiers pour la détection d'échiquier : comparer les deux options sur un petit échantillon de frames du catalogue pilote, avant de s'engager sur l'une ou l'autre.
4. Pipeline d'extraction et de détection : extraction des frames, détection d'échiquier et conversion en FEN, sur le catalogue pilote, avec l'option retenue à l'étape précédente.
5. Base d'index et serveur MCP : mise en place de la collection FEN, vidéo, timestamp et de l'outil MCP qui l'interroge.
6. Intégration au graphe : branchement du serveur MCP au nœud YouTube existant, avec repli sur la recherche par mots clés si rien n'est trouvé.
7. Validation sur le catalogue pilote : vérification de la qualité de détection et de la pertinence des résultats avant d'élargir.
8. Élargissement progressif du catalogue, une fois le pipeline validé.
