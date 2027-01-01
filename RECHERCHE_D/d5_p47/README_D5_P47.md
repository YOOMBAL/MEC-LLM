# D5-P47 — pronoms indirects au passé composé

## Objectif
Reconnaître les constructions actives contrôlées « Le technicien lui a parlé » et « Les techniciens leur ont répondu », y compris la négation explicite.

## Lexique et contrôles
Chaque participe passé est déclaré avec sa forme, son lemme, son prédicat et une forme support P45 et le nombre du sujet correspondant. La forme support doit correspondre à un verbe dative présent, lexicalisé, unique.

- `lui` reste destinataire singulier ; `leur` reste destinataire pluriel.
- `a/ont` est vérifié contre le nombre du sujet.
- Le participe passé n'est pas accordé avec le destinataire COI.
- Les marqueurs négatifs `pas/point/jamais/plus` sont conservés comme polarité négative.
- L'extrait, les offsets et la preuve originaux sont préservés pour P36/P17.

## Limites
Auxiliaire avoir uniquement, une seule phrase et un seul clitique dative. Les COD simultanés, l'auxiliaire être, le passif, les propositions multiples et les formes non lexicalisées restent hors périmètre. Tests internes, non indépendants.

## Tests
`python -m unittest discover -s RECHERCHE_D/d5_p47 -p "test_*.py" -v`
