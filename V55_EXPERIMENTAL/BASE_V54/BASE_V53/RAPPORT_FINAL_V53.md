# RAPPORT FINAL — MEC-LLM V53

**Verdict : VALIDÉ SOUS RÉSERVE**
**Espace indépendant :** `/home/user/MEC-LLM/V53_EXPERIMENTAL/` (référence `BASE_V52/`, `V24`–`V52` intactes)
**Évaluation externe :** `NON RÉALISÉE — PROTOCOLE PRÉPARÉ`

## 1. Architecture V53 (12 modules fonctionnels + 3 scripts)
- `mec_quantites_v53.py` (M01) : bornes strictes (`<`, `>`) vs inclusives (`<=`, `>=`, `==`) et intervalles.
- `mec_composition_semantique_v53.py` (M02) : portées (`PAR_PERSONNE`, `PAR_JOUR`, `UNITAIRE`, `TOTAL`).
- `mec_negations_v53.py` (M03) : négations simples, interdictions, négations partielles, universelles.
- `mec_conditions_v53.py` (M04) : conditions nécessaires, suffisantes, exclusives, exceptions.
- `mec_normalisation_v53.py` (M05) : représentation normalisée avec provenance et équivalence.
- `mec_unites_v53.py` (M06) : dimensions et conversions explicites traçables.
- `mec_paraphrases_v53.py` (M07) : équivalences sémantiques et rejet des fausses équivalences.
- `mec_desambiguation_v53.py` (M08) : désambiguïsation contextuelle prudente.
- `mec_fidelite_v53.py` (M09) : détection de corruptions sémantiques.
- `mec_apprentissage_semantique_v53.py` (M10) : hypothèses validées ou rejetées selon contre-exemples.
- `mec_resolution_v53.py` (M11) : vérification de contraintes depuis le texte brut.
- `mec_auditeur_v53.py` (M12) : audit indépendant et scellement SHA-256.

## 2. Résultats clés
- **Suite V53 (`S01`–`S12`, 120 expériences)** : **120/120** (`7.75 / 7.79 / 13.15 ms` sur 3 cycles).
- **Régression spécifique des 3 échecs V52 (`B1`, `B2`, `C4`)** : **3/3 réussis** (`S11.01`–`S11.03`).
- **Tests aveugles renforcés (150 cas, `seed=20261228`)** : **150/150** (`A=50/50`, `B=50/50`, `C=50/50`).
- **Ablations (`mec_ablations_v53.py`)** :
  - Avec `M09` (fidélité) : **10/10** corruptions sémantiques détectées.
  - Sans `M09` : **0/10** corruptions détectées.
  - Sans `M01` : `0/10` bornes extraites.
  - Sans `M05` : portée et provenance perdues.

## 3. Non-régression complète (3 cycles sur 29 versions `V25.1` → `V53`)
| Version | Cycle 1 | Cycle 2 | Cycle 3 |
|---|---:|---:|---:|
| **V53** | **120/120 (7.75 ms)** | **120/120 (7.79 ms)** | **120/120 (13.15 ms)** |
| V52 | 120/120 (25.99 ms) | 120/120 (14.98 ms) | 120/120 (16.32 ms) |
| V51 | 120/120 (0.62 ms) | 120/120 (0.49 ms) | 120/120 (0.57 ms) |
| V50 | 120/120 (0.42 ms) | 120/120 (0.42 ms) | 120/120 (0.44 ms) |
| V49 | 120/120 (0.63 ms) | 120/120 (0.44 ms) | 120/120 (0.44 ms) |
| V48 | 120/120 (0.41 ms) | 120/120 (0.40 ms) | 120/120 (0.43 ms) |
| V47 | 120/120 (0.55 ms) | 120/120 (0.58 ms) | 120/120 (0.56 ms) |
| V46 | 120/120 (0.56 ms) | 120/120 (0.58 ms) | 120/120 (0.62 ms) |
| V45 | 120/120 (1.40 ms) | 120/120 (0.60 ms) | 120/120 (0.63 ms) |
| V44 | 120/120 (0.61 ms) | 120/120 (0.60 ms) | 120/120 (0.52 ms) |
| V43 | 100/100 (0.55 ms) | 100/100 (0.48 ms) | 100/100 (0.45 ms) |
| V42 | 100/100 (0.35 ms) | 100/100 (0.35 ms) | 100/100 (0.31 ms) |
| V41 | 100/100 (2.75 ms) | 100/100 (2.59 ms) | 100/100 (2.83 ms) |
| V40 | 100/100 (4.85 ms) | 100/100 (3.75 ms) | 100/100 (3.60 ms) |
| V39 | 100/100 (3.67 ms) | 100/100 (4.32 ms) | 100/100 (3.33 ms) |
| V38 | 100/100 (1.07 ms) | 100/100 (1.22 ms) | 100/100 (1.03 ms) |
| V37 | 100/100 (1.47 ms) | 100/100 (1.90 ms) | 100/100 (1.21 ms) |
| V36 | 90/90 (1.77 ms) | 90/90 (2.02 ms) | 90/90 (2.07 ms) |
| V35 | 80/80 (0.47 ms) | 80/80 (0.78 ms) | 80/80 (0.45 ms) |
| V34 | 80/80 (2.30 ms) | 80/80 (1.64 ms) | 80/80 (1.54 ms) |
| V33 | 80/80 (3.67 ms) | 80/80 (1.69 ms) | 80/80 (1.43 ms) |
| V32 | 70/70 (2.01 ms) | 70/70 (2.09 ms) | 70/70 (2.00 ms) |
| V31 | 60/60 (0.68 ms) | 60/60 (0.70 ms) | 60/60 (0.60 ms) |
| V30 | 50/50 (0.68 ms) | 50/50 (0.69 ms) | 50/50 (0.59 ms) |
| V29 | 40/40 (0.82 ms) | 40/40 (0.90 ms) | 40/40 (0.73 ms) |
| V28 | 14/14 (1.36 ms) | 14/14 (1.44 ms) | 14/14 (1.31 ms) |
| V27 | 14/14 (4.45 ms) | 14/14 (2.71 ms) | 14/14 (2.69 ms) |
| V26 | 17/17 (6.87 ms) | 17/17 (6.85 ms) | 17/17 (7.67 ms) |
| V25.1 | 27/27 | 27/27 | 27/27 |

**Anomalies de non-régression : 0**
