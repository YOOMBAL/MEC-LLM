# D5-P117 — Scorer dimensionnel des REPs MEC V61

P117 score les prédictions M/A en comparant les REP structurées aux références
après scellement des prédictions. Il réutilise le validateur sémantique V61 pour
les dimensions D1 à D7 et le contrôle d'inventions textuelles du comparateur D3.

## Contrat

Cas (prédicteur) :
- case_id
- input : phrase française
- partition : DEV, VALIDATION, TEST ou VAL-AVEUGLE
- category : strate d'évaluation

Références (scorer uniquement) :
- case_id
- expected.abstain
- expected.dimensions : sous-objets D1 à D7 contenant uniquement les critères
  réellement applicables à ce cas.

Prédictions : contrat P115/P116 (case_id, prediction, abstain, rule_ids,
evidence_ids, diagnostics facultatif).

## Exécution

    python -m unittest discover -s RECHERCHE_D/d5_p117 -p "test_*.py" -v

L'API principale est evaluer_systeme(cas, references, predictions, system_id).
Pour une comparaison appariée M/A, utiliser evaluer_systemes(...).

## Métriques et garde-fous

- D1 à D7 publiés séparément, avec numérateurs, dénominateurs et divergences.
- Inventions et inconnus signalés dans des compteurs distincts.
- Faux refus et fausses affirmations séparés des erreurs de contenu.
- Une abstention correcte n'est pas comptée comme une représentation sémantique
  correcte d'un sens déterminé.
- Les REPs multi-phrases sont rejetées par ce scorer mono-REP ; M15 n'est pas
  couvert ici.
- Les cas non notés dans une dimension n'entrent pas dans son dénominateur.

Le détecteur d'inventions est une heuristique existante du comparateur D3.
Ses drapeaux exigent une revue indépendante et ne constituent pas un oracle.
Les références ne sont jamais transmises au prédicteur.
