# D5-P53 — négation composée avec COD pluriel et double clitique

## Objectif
Assembler les déclarations P52 avec le résolveur négatif P51 pour des formes telles que :
- « Les techniciens ne les leur ont jamais donnés. »
- « Le technicien ne les leur a plus données. »

## Contrat
P53 exige explicitement des formes P52 COD au pluriel et des supports datifs singuliers/pluriels. P52 compile les vues P40/P47 ; P51 vérifie les deux antécédents, le COD/COI, la négation, l'accord du participe avec le COD et l'accord a/ont avec le sujet.

Aucune forme non déclarée n'est générée. Les trois rôles, l'original, la preuve, le SHA-256 et la polarité négative sont conservés.

## Tests
`python -m unittest discover -s RECHERCHE_D/d5_p53 -p "test_*.py" -v`

Tests internes, non indépendants.