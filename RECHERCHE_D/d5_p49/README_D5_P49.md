# D5-P49 — négation des doubles clitiques COD + COI

## Objectif
Reconnaître les formes négatives actives au temps simple :
- « Le technicien ne le lui donne pas. »
- « Le technicien ne le lui donne jamais. »
- « Le technicien ne le lui donne plus. »

## Contrat
P49 retire uniquement `ne/n` et le marqueur final reconnu, puis délègue les deux antécédents et les trois rôles à P48. Il restaure la phrase d'origine, les offsets du COD et du COI et la polarité négative. L'observation P17 conserve `agent/patient/destinataire`.

## Limites
Un seul marqueur final parmi `pas/point/jamais/plus`, une seule proposition et un temps simple actif lexicalisé. Temps composés, négation double, élision, autres pronoms et propositions multiples restent hors périmètre. Les contextes patient et destinataire restent distincts et explicites.

## Tests
`python -m unittest discover -s RECHERCHE_D/d5_p49 -p "test_*.py" -v`

Tests internes, non indépendants.
