# D5-P24 — parcours intégré du français vers E6

## Objectif
Réunir P22, P23, C12, P19 et P18 dans un parcours expérimental utilisant deux phrases françaises provenant de deux domaines distincts.

## Étapes
1. P22 analyse chaque phrase avec un lexique explicite.
2. P23 construit deux observations P17 candidates, en conservant le texte exact, la preuve, le localisateur et le SHA-256.
3. P24 construit une situation C12 avec deux fragments `FAIT: PREDICAT(arguments)` dérivés des arguments P22.
4. P19 vérifie que ces deux fragments existent dans C12 et que les prédicats/arités correspondent.
5. P18 exécute C12, évalue la paire P17 et crée une proposition E6 pour un arbitrage humain.

## Conditions
Les domaines, identifiants, preuves, localisateurs, contextes et justification d'ancrage sont déclarés par l'appelant. Le lexique d'entités/types et de verbes est explicite. Si une phrase est inconnue ou ambiguë, aucune proposition E6 n'est créée.

## Garde-fous
- E6 reste `proposee`, sans option retenue.
- Aucune entrée de connaissance E1 ni aucun label P17 n'est créé par P22/P23/P24.
- Une décision E6 appliquée devra passer par P20/P21 avant de devenir supervision.
- La vérification de prédicat/position ne prouve pas à elle seule l'équivalence du sens.

## Tests
python -m unittest discover -s RECHERCHE_D/d5_p24 -p "test_*.py" -v

Tests internes, non indépendants.
