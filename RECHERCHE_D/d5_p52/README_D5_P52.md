# D5-P52 — matrice explicite d'accord du COD et du sujet

## Objectif
Fournir une source lexicale unifiée pour P40 et P47 dans les constructions doubles au passé composé.

## Matrice COD
Une entrée distincte doit être fournie pour chaque forme voulue, par exemple :
- masculin singulier : `donné`
- féminin singulier : `donnée`
- masculin pluriel : `donnés`
- féminin pluriel : `données`

Aucune des quatre formes n'est produite par conjugaison automatique.

## Compilation des vues
Chaque déclaration contient explicitement la forme du participe, le lemme, le prédicat, les traits COD, la forme support P35 et les formes support P45 pour sujet singulier et pluriel.

Le compilateur vérifie que chaque support existe exactement une fois dans les lexiques P22/P45, puis crée les vues P40 (accord COD) et P47 (nombre du sujet et support a/ont). Il ne génère jamais un participe absent des déclarations.

## Tests
`python -m unittest discover -s RECHERCHE_D/d5_p52 -p "test_*.py" -v`

Tests internes, non indépendants.