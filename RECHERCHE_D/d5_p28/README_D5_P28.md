# D5-P28 — propagation du contrôle strict P22 vers P24/E6

## Objectif
Rendre le contrôle strict de l'accord passif réellement utilisable dans le parcours français complet, sans devoir appeler directement P22.

## Changements
- P23 accepte le paramètre `verifier_accord_passif` et le transmet à P22.
- P24 expose le même paramètre et l'applique aux deux phrases source/cible.
- Le mode permissif demeure le défaut pour préserver les appels historiques.
- En mode strict, une phrase passive sans traits lexicaux complets retourne INDETERMINE et bloque la création d'une proposition E6.
- Une contradiction d'accord retourne REFUS et bloque E6.
- Un accord vérifié ou non vérifié reste conservé dans le contexte de l'observation P17.

## Tests
5 tests couvrent P23 strict isolé, le parcours complet strict positif, l'abstention sur lexique incomplet, le mode permissif et le refus d'un participe mal accordé.

## Limites
La portée grammaticale reste celle de P27 : passif simple avec agent exprimé et traits de genre/nombre déclarés dans le lexique. Aucun genre ou nombre n'est deviné. Tests internes, non indépendants.

## Tests
python -m unittest discover -s RECHERCHE_D/d5_p28 -p "test_*.py" -v
