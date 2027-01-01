# D5-P50 — double clitique COD + COI au passé composé

## Objectif
Reconnaître les constructions actives contrôlées :
- « Le technicien le lui a donné. »
- « Le formateur la leur a donnée. »

## Contrôles indépendants
- P40 résout le COD et vérifie l'accord du participe avec l'antécédent COD antéposé.
- P47 résout le COI et vérifie l'accord du sujet avec `a/ont`.
- Le participant COI ne commande pas l'accord du participe.
- Les deux analyses doivent partager le même agent, le même lemme et le même prédicat.
- Les rôles `agent/patient/destinataire` restent ternaires et leurs deux antécédents restent sourcés.

## Limites
Auxiliaire avoir, une seule phrase, COD `le/la/les`, COI `lui/leur`, aucun marqueur négatif, aucune proposition multiple. Tests internes, non indépendants.

## Tests
`python -m unittest discover -s RECHERCHE_D/d5_p50 -p "test_*.py" -v`
