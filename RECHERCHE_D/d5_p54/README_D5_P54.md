# D5-P54 — complément indirect nominal explicite « à »

## Objectif
Reconnaître une relation ternaire dans une phrase avec groupes nominaux explicites :
« Le technicien donne le document à la cliente. »

## Contrat
- Le sujet, le COD et le destinataire sont résolus séparément dans le lexique exact.
- Le verbe doit être lexicalisé à la fois comme transitif COD P22 et comme dative P45, avec le même lemme, prédicat et temps.
- La forme verbale doit correspondre au nombre du sujet.
- Les trois identités agent/patient/destinataire doivent être distinctes.
- Le pont P17 conserve les groupes nominaux et les offsets exacts.

## Limites
Une phrase, temps simples actifs, préposition isolée « à » suivie d'un déterminant et d'un GN. Les contractions « au/aux », la négation, les temps composés, la coordination et les propositions multiples sont hors périmètre. Tests internes, non indépendants.

## Tests
`python -m unittest discover -s RECHERCHE_D/d5_p54 -p "test_*.py" -v`
