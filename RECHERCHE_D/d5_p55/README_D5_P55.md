# D5-P55 — contractions « au / aux » du complément indirect nominal

## Objectif
Étendre P54 aux formes contractées :
- « Le technicien donne le document au client. »
- « Les techniciens donnent les documents aux opérateurs. »

## Contrat
P55 développe techniquement `au` en `à le` et `aux` en `à les`, délègue la résolution au parseur P54, puis restaure le groupe destinataire original, la phrase et ses offsets. Le pont P17 conserve les rôles `agent/patient/destinataire` et le SHA-256 exact.

## Limites
Une seule contraction, une phrase, temps simples actifs, verbe P22/P45 compatible et GN lexicalisés. `à` non contracté, formes mixtes, contractions multiples, négation, temps composés, coordination et autres prépositions hors périmètre.

## Tests
`python -m unittest discover -s RECHERCHE_D/d5_p55 -p "test_*.py" -v`

Tests internes, non indépendants.
