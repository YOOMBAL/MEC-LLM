# RAPPORT FINAL — MEC-LLM V58

**Verdict : VALIDÉ SOUS RÉSERVE**
**Espace indépendant :** `/home/user/MEC-LLM/V58_EXPERIMENTAL/` (référence `BASE_V57/`, `V24`–`V57` intactes)
**Évaluation externe :** `NON RÉALISÉE — PROTOCOLE PRÉPARÉ`

## 1. Architecture V58 (12 modules fonctionnels + 3 scripts)
- `mec_observation_reguliere_v58.py` (M01) : identification de régularités candidates.
- `mec_hypotheses_v58.py` (M02) : génération d'hypothèses concurrentes.
- `mec_decouverte_regles_v58.py` (M03) : découverte de règles (`CONSTANTE`, `LINEAIRE`, `QUADRATIQUE`).
- `mec_conception_experiences_v58.py` (M04) : choix d'un point discriminant maximisant l'écart entre hypothèses.
- `mec_apprentissage_actif_v58.py` (M05) : comparaison actif vs passif à budget égal.
- `mec_predictions_v58.py` (M06) : prédictions scellées par SHA-256 avant observation.
- `mec_refutation_v58.py` (M07) : réfutation ou corroboration provisoire.
- `mec_limites_regles_v58.py` (M08) : domaine de validité et exceptions.
- `mec_consolidation_principes_v58.py` (M09) : mémoire de principes expérimentaux.
- `mec_generalisation_structurelle_v58.py` (M10) : `INTERPOLATION` / `EXTRAPOLATION` / `TRANSFERT_HYPOTHETIQUE`.
- `mec_reutilisation_principes_v58.py` (M11) : réutilisation de principes mémorisés.
- `mec_auditeur_scientifique_v58.py` (M12) : vérification indépendante des sceaux SHA-256.

## 2. Résultats clés
- **Suite V58 (`E01`–`E12`, 180 expériences)** : **180/180** (`1.27 / 0.98 / 0.87 ms` sur 3 cycles).
- **Tests aveugles indépendants (`seeds=[801..805]`, 5 jeux × 50 cas)** : **250/250**.
- **Comparaison actif/passif & ablations (`mec_ablations_v58.py`, 50 cas)** :
  - Actif vs passif à budget égal : **50/50** vs **0/50**.
  - `M12` (falsifications de sceaux SHA-256 détectées) : **50/50** vs `0/50` sans `M12`.

## 3. Non-régression complète (3 cycles sur 34 versions `V25.1` → `V58`)
| Version | Cycle 1 | Cycle 2 | Cycle 3 |
|---|---:|---:|---:|
| **V58** | **180/180 (1.27 ms)** | **180/180 (0.98 ms)** | **180/180 (0.87 ms)** |
| V57 | 120/120 (0.74 ms) | 120/120 (0.74 ms) | 120/120 (0.61 ms) |
| V56 | 120/120 (1.45 ms) | 120/120 (1.59 ms) | 120/120 (1.09 ms) |
| V55 | 120/120 (1.74 ms) | 120/120 (1.64 ms) | 120/120 (1.62 ms) |
| V54 | 120/120 (6.63 ms) | 120/120 (7.11 ms) | 120/120 (6.19 ms) |
| V53 | 120/120 (7.42 ms) | 120/120 (7.84 ms) | 120/120 (7.68 ms) |
| V52 | 120/120 (14.61 ms) | 120/120 (15.69 ms) | 120/120 (25.02 ms) |
| V51 | 120/120 (0.45 ms) | 120/120 (0.47 ms) | 120/120 (0.75 ms) |
| V50 | 120/120 (0.38 ms) | 120/120 (0.60 ms) | 120/120 (0.62 ms) |
| V49 | 120/120 (0.66 ms) | 120/120 (0.48 ms) | 120/120 (0.40 ms) |
| V48 | 120/120 (0.44 ms) | 120/120 (0.38 ms) | 120/120 (0.41 ms) |
| V47 | 120/120 (0.62 ms) | 120/120 (0.79 ms) | 120/120 (0.53 ms) |
| V46 | 120/120 (0.62 ms) | 120/120 (0.82 ms) | 120/120 (0.57 ms) |
| V45 | 120/120 (0.91 ms) | 120/120 (0.95 ms) | 120/120 (0.61 ms) |
| V44 | 120/120 (0.54 ms) | 120/120 (0.54 ms) | 120/120 (0.57 ms) |
| V43 | 100/100 (0.70 ms) | 100/100 (0.74 ms) | 100/100 (0.71 ms) |
| V42 | 100/100 (0.39 ms) | 100/100 (0.30 ms) | 100/100 (0.36 ms) |
| V41 | 100/100 (2.72 ms) | 100/100 (2.75 ms) | 100/100 (2.51 ms) |
| V40 | 100/100 (4.92 ms) | 100/100 (4.32 ms) | 100/100 (2.74 ms) |
| V39 | 100/100 (3.76 ms) | 100/100 (5.54 ms) | 100/100 (3.65 ms) |
| V38 | 100/100 (1.60 ms) | 100/100 (1.05 ms) | 100/100 (1.04 ms) |
| V37 | 100/100 (4.53 ms) | 100/100 (2.01 ms) | 100/100 (1.27 ms) |
| V36 | 90/90 (1.63 ms) | 90/90 (1.90 ms) | 90/90 (1.71 ms) |
| V35 | 80/80 (0.56 ms) | 80/80 (0.53 ms) | 80/80 (0.46 ms) |
| V34 | 80/80 (2.44 ms) | 80/80 (1.57 ms) | 80/80 (1.49 ms) |
| V33 | 80/80 (1.99 ms) | 80/80 (1.36 ms) | 80/80 (1.41 ms) |
| V32 | 70/70 (1.94 ms) | 70/70 (2.12 ms) | 70/70 (1.92 ms) |
| V31 | 60/60 (1.01 ms) | 60/60 (0.96 ms) | 60/60 (0.66 ms) |
| V30 | 50/50 (0.61 ms) | 50/50 (0.60 ms) | 50/50 (0.57 ms) |
| V29 | 40/40 (0.79 ms) | 40/40 (0.75 ms) | 40/40 (0.83 ms) |
| V28 | 14/14 (1.42 ms) | 14/14 (1.62 ms) | 14/14 (1.43 ms) |
| V27 | 14/14 (3.01 ms) | 14/14 (4.49 ms) | 14/14 (3.25 ms) |
| V26 | 17/17 (7.39 ms) | 17/17 (10.58 ms) | 17/17 (8.81 ms) |
| V25.1 | 27/27 | 27/27 | 27/27 |

**Anomalies de non-régression : 0**
