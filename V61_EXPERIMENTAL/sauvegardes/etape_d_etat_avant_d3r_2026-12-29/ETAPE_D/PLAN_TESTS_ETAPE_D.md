# PLAN DE TESTS — ÉTAPE D (V61) — préparation D0, rien d'implémenté

## Fichiers de tests prévus (un par sous-étape, tous sous `tests/`)

| Fichier | Sous-étape | Contenu |
|---|---|---|
| `tests/mec_tests_m13_perception_d.py` | D1 | tokenisation (élisions l'/qu'/n', ponctuation), morphologie (flexions → lemme+temps+personne+nombre, pluriels, accents), formes inconnues → incertitude `formulation_inhabituelle` ; étiquetage des 11 structures (passive, inversion, dislocation, apposition, subordonnée, coordonnée, relative, incise, négation complexe, multi-événements, multi-participants) |
| `tests/mec_tests_m14_semantique_d.py` | D2/D3 | REP mono-phrase conforme R1–R13 ; rôles depuis structures (position ≠ fonction) ; quantités (unités, opérateurs, fractions, distributifs) ; temps/chronologie (enum du schéma, convention plus-que-parfait) |
| `tests/mec_tests_m15_contexte_d.py` | D4 | coréférence intra/inter-phrases ; état de dialogue (registre, salience — scores uniquement) ; les six compteurs (addendum §3) ; `y` existentiel vs anaphorique ; possession du possessif ; ambiguïtés conservées |
| `tests/mec_tests_comparaison_baseline_d.py` | D4 | comparaison M14 vs constructeur C sur les mêmes données : exactitude, erreurs, abstentions, ambiguïtés, inventions (zéro), erreurs de coréférence, régressions par dimension — abstention correcte ≠ compréhension correcte |
| `tests/mec_tests_banc_evaluation_d.py` | D4 | run FINAL sur `BANC_EVALUATION_FIGE.json` v1.0.1 (aucune modification du banc possible) : verdict par cas, traces JSON individuelles, ventilation D1–D7, six compteurs, comparaison baseline |

## Jeux de données

- **Banc d'évaluation figé** : `ETAPE_D/banc_evaluation/BANC_EVALUATION_FIGE.json` v1.0.1 — 130 cas (D1 21, D2 18, D3 18, D4 15, D5 28, D6 12, D7 18), 15 multi-phrases, 71 difficiles re-lus, 3 ambiguïtés réelles, SHA-256 + témoins externes (v1.0.0 ET v1.0.1). **Premier run autorisé : D2 (journalisé) ; run final : D4.**
- **Banc de développement** : `ETAPE_D/banc_developpement_d0.json` (20 phrases, journalisé, jamais preuve) — utilisable pendant l'ingénierie, extension journalisée seulement.
- **Non-régression permanente** : robustesse 13/13, équivalences 20/20, A–D 26/26, protections BASE_V60 363/363 et patrimoine 6818/6818 à chaque jalon.

## Critères de décision (rappel cahier §11)

Structure 100 % · chaque dimension ≥ 85 % (dénominateurs exacts, échecs listés) · aucune régression non signalée vs baseline · inventions = 0 (listées) · journal des règles sans `À SUPPRIMER` résiduelle · scores jamais présentés comme preuve de compréhension générale du français.
