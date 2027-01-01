# D5-P48 — double clitique COD + COI

## Objectif
Reconnaître une seule construction active aux temps simples :
- « Le technicien le lui donne. »
- « Le formateur la leur donne. »

## Contrat
- Ordre imposé : sujet + COD `le/la/les` + COI `lui/leur` + verbe lexicalisé.
- Le contexte patient et le contexte destinataire sont obligatoirement séparés.
- P35 résout le patient ; P45 résout le destinataire.
- Les deux analyses doivent retrouver le même agent, le même lemme, le prédicat et le temps.
- Les trois identités agent/patient/destinataire doivent être distinctes.
- La sortie P17 conserve les trois rôles et les deux traces d'antécédents ; aucune réduction binaire.

## Limites
Présent, imparfait ou futur simple uniquement ; aucune négation, élision, proposition multiple, temps composé ou clitique supplémentaire. Pas de sélection par récence. Tests internes, non indépendants.

## Tests
`python -m unittest discover -s RECHERCHE_D/d5_p48 -p "test_*.py" -v`
