# RAPPORT FINAL — MEC-LLM V52

**Verdict : VALIDÉ SOUS RÉSERVE**
**Espace indépendant :** `/home/user/MEC-LLM/V52_EXPERIMENTAL/` (référence `BASE_V51/`, `V24`–`V51` intactes)
**Évaluation externe :** `NON RÉALISÉE — PROTOCOLE PRÉPARÉ`

## 1. Architecture V52 (12 modules fonctionnels + 3 scripts d'évaluation)
- `mec_analyse_fr_v52.py` (M01) : analyse linguistique déterministe (quantités/unités, négations, exceptions, conditions, comparaisons, connecteurs, pronoms).
- `mec_intentions_v52.py` (M02) : identification des intentions et détection d'ambiguïté.
- `mec_extraction_v52.py` (M03) : extraction des entités et contraintes avec position textuelle.
- `mec_formalisation_v52.py` (M04) : représentation formelle structurée avec provenance.
- `mec_fidelite_v52.py` (M05) : contrôle de fidélité sémantique texte ↔ représentation.
- `mec_construction_probleme_v52.py` (M06) : construction du problème et sélection des règles.
- `mec_resolution_v52.py` (M07) : résolution déterministe et réutilisation de l'induction V50/V51.
- `mec_validation_v52.py` (M08) : validation indépendante des solutions.
- `mec_ambiguite_v52.py` (M09) : classification `CLAIR` / `AMBIGU` / `INCOMPLET` / `CONTRADICTOIRE` / `SOUS_DETERMINE`.
- `mec_apprentissage_erreurs_v52.py` (M10) : registre d'erreurs et contrôle de non-régression.
- `mec_reponses_v52.py` (M11) : génération de réponses en français naturel.
- `mec_auditeur_v52.py` (M12) : audit indépendant de bout en bout et scellement SHA-256.
- Scripts : `mec_tests_v52.py` (120 expériences), `mec_tests_aveugles_v52.py` (Jeux A/B/C), `mec_ablations_v52.py` (A–E).

## 2. Résultats clés
- **Suite V52 (`T01`–`T12`)** : première passe **110/120** (bug réel détecté dans `M05` sur `T11` sans unité) → corrigé → **120/120** (`27.67 / 20.59 / 21.03 ms` sur 3 cycles).
- **Jeux inédits et aveugles (A, B, C)** : **12/15** (`sha256=7d879b8a6a7e...`). Les 3 échecs (`B1`, `B2`, `C4`) sont dus à la préposition `de` dans *« maximum de 20 euros »* / *« minimum de 10 euros »* et sont conservés intacts dans `MATRICE_ERREURS_V52.md`.
- **Ablations sur les 15 cas aveugles** :
  - A (V52 complète) : **12/15**
  - B (sans analyse linguistique M01) : **7/15** (−5 cas)
  - C (sans formalisation M04) : **1/15** (−11 cas)
  - D (sans contrôle de fidélité M05) : **12/15** (impact nul sur ce lot sans représentation corrompue)
  - E (sans validation M08) : une fausse solution hors bornes (`99 euro` vs max `10 euro`) n'est plus rejetée.

## 3. Non-régression complète (3 cycles sur 28 versions `V25.1` → `V52`)
| Version | Cycle 1 | Cycle 2 | Cycle 3 |
|---|---:|---:|---:|
| **V52** | **120/120 (27.67 ms)** | **120/120 (20.59 ms)** | **120/120 (21.03 ms)** |
| V51 | 120/120 (0.85 ms) | 120/120 (0.81 ms) | 120/120 (0.80 ms) |
| V50 | 120/120 (0.62 ms) | 120/120 (0.74 ms) | 120/120 (0.64 ms) |
| V49 | 120/120 (1.08 ms) | 120/120 (0.68 ms) | 120/120 (0.55 ms) |
| V48 | 120/120 (1.15 ms) | 120/120 (0.71 ms) | 120/120 (0.63 ms) |
| V47 | 120/120 (1.02 ms) | 120/120 (0.64 ms) | 120/120 (0.62 ms) |
| V46 | 120/120 (1.09 ms) | 120/120 (0.71 ms) | 120/120 (0.98 ms) |
| V45 | 120/120 (0.84 ms) | 120/120 (0.88 ms) | 120/120 (0.90 ms) |
| V44 | 120/120 (1.24 ms) | 120/120 (0.65 ms) | 120/120 (0.56 ms) |
| V43 | 100/100 (1.31 ms) | 100/100 (0.61 ms) | 100/100 (0.51 ms) |
| V42 | 100/100 (0.39 ms) | 100/100 (0.40 ms) | 100/100 (0.37 ms) |
| V41 | 100/100 (6.14 ms) | 100/100 (3.64 ms) | 100/100 (2.85 ms) |
| V40 | 100/100 (4.10 ms) | 100/100 (3.13 ms) | 100/100 (3.17 ms) |
| V39 | 100/100 (3.86 ms) | 100/100 (4.05 ms) | 100/100 (6.48 ms) |
| V38 | 100/100 (1.41 ms) | 100/100 (1.40 ms) | 100/100 (1.31 ms) |
| V37 | 100/100 (1.87 ms) | 100/100 (1.61 ms) | 100/100 (1.49 ms) |
| V36 | 90/90 (2.79 ms) | 90/90 (2.24 ms) | 90/90 (1.78 ms) |
| V35 | 80/80 (0.62 ms) | 80/80 (0.58 ms) | 80/80 (0.53 ms) |
| V34 | 80/80 (2.10 ms) | 80/80 (1.93 ms) | 80/80 (1.85 ms) |
| V33 | 80/80 (2.05 ms) | 80/80 (1.77 ms) | 80/80 (1.66 ms) |
| V32 | 70/70 (2.91 ms) | 70/70 (2.39 ms) | 70/70 (2.19 ms) |
| V31 | 60/60 (0.99 ms) | 60/60 (0.82 ms) | 60/60 (0.94 ms) |
| V30 | 50/50 (1.15 ms) | 50/50 (0.81 ms) | 50/50 (0.77 ms) |
| V29 | 40/40 (1.22 ms) | 40/40 (0.93 ms) | 40/40 (1.62 ms) |
| V28 | 14/14 (2.04 ms) | 14/14 (1.53 ms) | 14/14 (3.29 ms) |
| V27 | 14/14 (4.93 ms) | 14/14 (3.72 ms) | 14/14 (4.16 ms) |
| V26 | 17/17 (12.64 ms) | 17/17 (11.06 ms) | 17/17 (11.94 ms) |
| V25.1 | 27/27 | 27/27 | 27/27 |

**Anomalies de non-régression : 0**

## 4. Intégrité
- Empreintes SHA-256 : `EMPREINTES_SHA256_V52.txt` (base : `EMPREINTES_BASE_V51.txt`, 9 `.py` de V51).
- Voir `MATRICE_ERREURS_V52.md` et `LIMITES_V52.md`.
