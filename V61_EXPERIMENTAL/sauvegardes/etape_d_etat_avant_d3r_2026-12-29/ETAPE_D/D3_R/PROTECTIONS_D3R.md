# PROTECTIONS ET EMPREINTES À CONSERVER (GO D3-R §7.10)

**Horodatage du relevé** : 2026-12-29T23:02:11.626Z · **Statut** : diagnostic D3-R livré, point d'arrêt respecté — aucun module, attendu, gel ou banc modifié (vérifié par re-calcul ci-dessous).

## 1. Modules et socle (à conserver intacts pendant toute la campagne D3-R)

| Fichier | SHA-256 (relevé) | Garde |
|---|---|---|
| `modules/mec_m13_perception_v61.py` | `085ba302b5a18d9a…` | gel D1 — 085ba302… |
| `tests/mec_tests_m13_v61.py` | `f1d5a69c58137626…` | gel D1 — f1d5a69c… |
| `modules/mec_m14_semantique_v61.py` | `e6b2c0c0161feb36…` | gel D2 — e6b2c0c0… |
| `modules/mec_semantique_v61.py` | `91aff036b228dac5…` | gel code V61 (M11 baseline) |
| `modules/mec_validateur_semantique_v61.py` | `12ffc6d138204af4…` | gel code V61 (M12) |
| `SCHEMA_DONNEES_SEMANTIQUES_V61.json` | `6d93c1560f108082…` | 6d93c156…6bfc (INCHANGÉ depuis V61) |
| `ETAPE_D/banc_evaluation/BANC_EVALUATION_FIGE.json` | `ebd8c2f0fd357066…` | banc v1.0.1 FIGÉ |

## 2. Gels et manifestes (historique à ne jamais réécrire)

| Manifeste | Contenu | SHA-256 (relevé) |
|---|---|---|
| `manifestes/GEL_CODE_V61.json` | empreintes historiques | `fe358baf2cb8af01…` |
| `ETAPE_D/manifestes/GEL_M13_D1.json` | empreintes historiques | `52750a21a627d9d7…` |
| `ETAPE_D/manifestes/GEL_M14_D2.json` | empreintes historiques | `6e69299f71af323a…` |
| `ETAPE_D/manifestes/GEL_D3.json` | empreintes historiques | `539cb378cdd2d046…` |
| `ETAPE_D/manifestes/EMPREINTES_AVANT_D3.json` | empreintes historiques | `daa9a2f70a5641ce…` |
| `ETAPE_D/manifestes/CASES_D3_MONO.json` | empreintes historiques | `e80ea7fe369ffda9…` |
| `ETAPE_D/manifestes/GEL_M13_D1.json` | empreintes historiques | `52750a21a627d9d7…` |

## 3. Résultats D3 (définitivement préservés — AN-12 : banc non-aveugle, régression seulement)

| Livrable | SHA-256 (relevé) |
|---|---|
| `ETAPE_D/PLAN_EVAL_D3.md` | `3bf50cabf0419d62…` |
| `ETAPE_D/TRACES_D3_M14_SORTIES.json` | `e352ca1e697fd079…` |
| `ETAPE_D/TRACES_D3_M11_SORTIES.json` | `978f03037118019a…` |
| `ETAPE_D/RESULTATS_D3.json` | `bcef0cb4111f4cf0…` |
| `ETAPE_D/comparateur_d3.py` | `86be734900a9143a…` |
| `ETAPE_D/RAPPORT_D3.md` | `6794ff1a9fd1ee88…` |
| `ETAPE_D/BASELINE_M14_BANC_DEV.sha256` | `5241f071b11f01bd…` |
| `ETAPE_D/TRACES_M14_D2.json` | `84dfca049b68d326…` |
| `ETAPE_D/JOURNAL_REGLES_M13M14M15.md` | `ce6d61a8481161e8…` |

Clés scellées D3 : sorties M14 `e352ca1e697fd079…`, sorties M11 `978f03037118019a…`, liste cas `e80ea7fe369ffda9…`.

## 4. Sauvegardes d'état existantes (répertoires à ne pas modifier)

- `sauvegardes/b_corr_v1/` (5 fichiers)
- `sauvegardes/c_corr_v1/` (5 fichiers)
- `sauvegardes/d_corr_int/` (5 fichiers)
- `sauvegardes/d_corr_v1/` (5 fichiers)
- `sauvegardes/etape_c_etat_no_go_2026-12-29/` (113 fichiers)
- `sauvegardes/etape_d_banc_evaluation_temoin_2026-12-29/` (8 fichiers)
- `sauvegardes/etape_d_banc_evaluation_temoin_2026-12-29_v1_0_1/` (4 fichiers)
- `sauvegardes/etape_d_etat_avant_d1_2026-12-29/` (549 fichiers)
- `sauvegardes/etape_d_etat_avant_d2_2026-12-29/` (522 fichiers)

## 5. Règles de protection pour la campagne D3-R

1. M14 est le SEUL module modifiable (Option A) — rupture de gel D2 assumée par la nouvelle autorisation, re-gel D3-R en fin de campagne.
2. M13, M11, M12, schéma, banc 130 + manifeste + témoins, attendus historiques, VERIF_BASE_V60, gels D1/D2/D3 : JAMAIS modifiés.
3. Toute modification de M14 exige : règle déclarée AVANT (section H du journal), tests justifiés, mesure archivée, empreinte publiée.
4. B-DEV/B-VAL : gels séparés ; B-VAL attendus scellés avant tout run.
5. Un diff de fin de campagne contre les empreintes ci-dessus doit montrer UNIQUEMENT : M14, tests M14, journal (extension H), nouveaux bancs/manifestes, rapports.

## 6. Vérification d'intégrité au moment du relevé

- M13 : empreinte identique au gel D1 ✓
- Banc d'évaluation : empreinte identique au gel D3 ✓ (re-calculée)
- Témoins v1.0.1 : 4/4 identiques au banc vivant (vérifié en D3)
- Tests M13 : 65/65 · Tests M14 : 39/39 (re-run de confirmation en fin de mission D3-R)
