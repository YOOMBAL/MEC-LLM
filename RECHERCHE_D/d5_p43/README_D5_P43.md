# D5-P43 — négation des clitiques COD aux temps simples

## Objectif
Reconnaître le patron négatif restreint « ne/n + clitique COD + verbe lexicalisé + pas/point » au présent, à l'imparfait et au futur simple.

## Règles
- La forme verbale doit déjà exister dans le lexique P22 et être explicitement rattachée à un temps simple.
- Le clitique est résolu par P35/P38 sur une phrase technique affirmative.
- La polarité négative, l'extrait exact et les offsets sont restaurés depuis la phrase originale.
- Les antécédents absents ou ambigus, les verbes inconnus et les négations incomplètes ou multiples provoquent l'abstention.

## Périmètre exclu
Passé composé, auxiliaire être, passif, pronoms indirects, propositions multiples, « jamais / plus / aucun / rien » et négations mal placées. La micro-grammaire n'ajoute aucune conjugaison ni synonymie.

## Tests
`python -m unittest discover -s RECHERCHE_D/d5_p43 -p "test_*.py" -v`

Tests internes, non indépendants.
