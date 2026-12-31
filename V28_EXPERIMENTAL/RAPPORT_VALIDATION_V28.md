# RAPPORT DE VALIDATION — MEC-LLM V28

**Date** : 2026-12-28  
**Espace indépendant** : `/home/user/MEC-LLM/V28_EXPERIMENTAL/`  
**Protection des historiques** : V24, V25, `V25_AUDIT_FINAL`, `V25_1_EXPERIMENTAL`, `V26_EXPERIMENTAL` et `V27_EXPERIMENTAL` **intacts**.  
**Décision finale** : **VALIDÉ SOUS RÉSERVE** *(capacités démontrées sur le périmètre expérimental multi-paragraphes défini ; la compréhension générale de textes français longs totalement libres reste un objectif futur — V29 non commencée)*.

---

## 1. Résultats par axe

| Axe | Tests | Résultat | Statut |
|---|---|---|---|
| **A. Segmentation** | `AXE_A.1` → `AXE_A.2` | **2/2** | **Réussi** |
| **B/E/F. Syntaxe, temps, conditions** | `AXE_B.1` → `AXE_B.4`, `AXE_E.1` | **5/5** | **Réussi** |
| **C. Coréférence longue distance** | `AXE_C.1` → `AXE_C.2` | **2/2** | **Réussi** |
| **D. Cohérence globale** | `AXE_D.1` → `AXE_D.3` | **3/3** | **Réussi** |
| **G/H. Questions multi-passages scellées** | `AXE_G.1`, `AXE_H.1` | **2/2** | **Réussi** |

## 2. Trois cycles finaux indépendants

| Cycle | V28 (`mec_tests_v28.py`) | Non-régression V27 | Non-régression V26 | Non-régression V25.1 | Anomalies |
|---|---|---|---|---|---|
| **Cycle 1** | **14/14** (1.42 ms) | **14/14** (2.73 ms) | **17/17** (5.96 ms) | **27/27** | 0 |
| **Cycle 2** | **14/14** (1.36 ms) | **14/14** (2.72 ms) | **17/17** (6.21 ms) | **27/27** | 0 |
| **Cycle 3** | **14/14** (1.47 ms) | **14/14** (2.74 ms) | **17/17** (6.20 ms) | **27/27** | 0 |

## 3. Commandes de reproduction

```bash
cd /home/user/MEC-LLM/V28_EXPERIMENTAL
python3 mec_tests_v28.py
python3 BASE_V27/mec_tests_v27.py
python3 BASE_V27/BASE_V26/mec_tests_v26.py
python3 BASE_V27/BASE_V26/BASE_V25_1/mec_tests_v25_1.py
sha256sum -c EMPREINTES_SHA256_V28.txt
```
