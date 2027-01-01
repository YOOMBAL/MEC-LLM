# D5-P29 — banc métamorphique français P22/P26

## Objectif
Mesurer des invariants de structure par transformations contrôlées de phrases françaises.

## Groupes de cas
Le banc contient 16 cas :
- 5 invariances attendues (actif/passif, masculin/féminin/pluriel, casse/ponctuation);
- 6 changements devant produire une signature différente (polarité, rôles, prédicat, identités, type);
- 1 refus pour désaccord grammatical;
- 3 abstentions (agent passif absent, entité inconnue, verbe inconnu);
- 1 ambiguïté lexicale.

## Sortie
Le script imprime un JSON avec attendu, obtenu, statuts P22, invariants/différences P26, conformité et taux par famille. Une erreur de contrat fait sortir le script avec code 1.

## Qualification
Ce banc est **interne, conçu par le développeur et non indépendant**. Il teste seulement les comportements encodés et les lexiques déclarés. Il ne démontre pas la compréhension générale du français, ni une découverte scientifique ou une vérité sémantique.

## Exécution
python RECHERCHE_D/d5_p29/banc_metamorphique_fr_p29.py

## Tests
python -m unittest discover -s RECHERCHE_D/d5_p29 -p "test_*.py" -v
