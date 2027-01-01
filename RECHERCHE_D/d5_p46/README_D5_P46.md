# D5-P46 — négation des pronoms indirects « lui / leur »

## Objectif
Reconnaître les formes négatives contrôlées « ne lui/leur VERBE pas/point/jamais/plus ».

## Règles
- P46 enlève uniquement les marqueurs de négation pour déléguer la résolution et l'accord à P45.
- P45 garde le nombre du destinataire, la preuve et le rôle `destinataire`.
- P46 restaure l'extrait exact, les offsets et la polarité négative.
- Les marqueurs manquants, multiples ou mal placés provoquent l'abstention.

## Limites
Temps simples explicitement lexicalisés seulement. Les temps composés, les COD simultanés, les doubles clitiques, les propositions multiples et les négations autres que « pas/point/jamais/plus » restent hors périmètre. Tests internes, non indépendants.

## Tests
`python -m unittest discover -s RECHERCHE_D/d5_p46 -p "test_*.py" -v`
