# D5-P78 — Audit de diversité contextuelle

**Statut : diagnostic descriptif ajouté aux classes candidates ; aucune décision grammaticale automatique.**

## Objectif

Une forme présente dans de nombreux environnements différents peut mériter un examen plus prudent. P78 calcule, pour chaque forme observée dans TRAIN, la distribution de ses contextes immédiats gauche/droite et une entropie contextuelle normalisée.

L'indicateur signale les profils fortement dispersés. Il ne prétend pas distinguer automatiquement polysémie, homonymie, variation syntaxique, bruit ou diversité normale du corpus.

## Règles

- Reprendre la déduplication des phrases tokenisées de P74.
- Compter le support en phrases distinctes, les occurrences et les contextes directionnels.
- Calculer l'entropie normalisée des observations de contexte.
- Marquer les formes à support insuffisant sans conclure.
- Signaler une diversité élevée uniquement si les minima de support et de nombre de contextes sont atteints et si le seuil d'entropie est dépassé.
- Associer les diagnostics aux classes candidates P74, sans modifier, supprimer ou promouvoir aucune classe.
- Conserver les contextes et comptages permettant l'audit.

## Exécution

    python -m unittest discover -s RECHERCHE_D/d5_p78 -p "test_*.py" -v

## Interprétation

Une entropie élevée signifie que les observations de contexte sont réparties sur plusieurs types de contextes. Ce signal peut déclencher un réexamen humain, mais ne prouve pas une multiplicité de sens. Un faible score n'établit pas non plus une catégorie grammaticale.

Les seuils sont des paramètres expérimentaux à fixer avant toute évaluation indépendante.
