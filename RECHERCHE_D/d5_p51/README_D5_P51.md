# D5-P51 — négation du double clitique au passé composé

## Objectif
Reconnaître les constructions négatives actives :
- « Le technicien ne le lui a jamais donné. »
- « Le formateur ne la leur a plus donnée. »

## Contrôles
P51 retire seulement les marqueurs négatifs, délègue les deux antécédents et les accords à P50, puis restaure la phrase source et la polarité négative.

- P40 contrôle l'accord du participe avec le COD antéposé.
- P47 contrôle l'accord du sujet avec `a/ont`, sans accorder le participe avec le COI.
- Les rôles `agent/patient/destinataire`, les deux preuves et les offsets sont préservés dans P17.

## Limites
Auxiliaire avoir, une phrase, COD `le/la/les`, COI `lui/leur`, un seul marqueur final parmi `pas/point/jamais/plus`. Les négations multiples, élisions, autres clitiques et propositions multiples restent hors périmètre.

## Tests
`python -m unittest discover -s RECHERCHE_D/d5_p51 -p "test_*.py" -v`

Tests internes, non indépendants.
