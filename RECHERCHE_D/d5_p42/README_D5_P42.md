# D5-P42 — négation des clitiques COD au passé composé

## Objectif
Reconnaître un patron négatif restreint avec pronom COD antéposé et auxiliaire avoir : « Le capteur ne l'a pas mesurée », « Le technicien ne les a point contrôlées ».

## Patron accepté
`DET + sujet + ne/n + clitique COD + a/ont + pas/point/jamais/plus + participe`

P42 retire uniquement les marqueurs négatifs pour réutiliser le contrôle positif P40, puis restaure la phrase originale et la polarité négative. L'accord du participe, l'accord sujet/auxiliaire et la résolution de l'antécédent ne sont pas réimplémentés ; ils sont validés par P40/P35/P38.

## Limites
Aucune permutation, double négation, négation incomplète, auxiliaire être, passif ou forme non lexicalisée. Toute structure différente s'abstient. La phrase d'origine, les offsets, les preuves et le SHA-256 sont conservés.

## Tests
`python -m unittest discover -s RECHERCHE_D/d5_p42 -p "test_*.py" -v`

Tests internes, non indépendants.
