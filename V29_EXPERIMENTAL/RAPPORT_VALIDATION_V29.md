# RAPPORT DE VALIDATION — MEC-LLM V29

**Date** : 2026-12-28  
**Espace indépendant** : `/home/user/MEC-LLM/V29_EXPERIMENTAL/`  
**Protection des historiques** : V24, V25, `V25_AUDIT_FINAL`, `V25_1_EXPERIMENTAL`, `V26_EXPERIMENTAL`, `V27_EXPERIMENTAL` et `V28_EXPERIMENTAL` **intacts**.  
**Décision finale** : **VALIDÉ SOUS RÉSERVE** *(capacités démontrées sur les jeux expérimentaux structurés de 8 catégories ; la compréhension générale et le transfert autonome sur domaines ouverts restent des objectifs futurs)*.

---

## 1. Résultats des 8 catégories (40 tests)

| Catégorie | Module | Résultat |
|---|---|---|
| **1. Classification épistémique** (`FAIT`, `OPINION`, `HYPOTHESE`, `ARGUMENT`, `CONCLUSION`) | `mec_modalites_v29.py` | **5/5 REUSSI** |
| **2. Synthèse multi-documents** (`DOC{k}_P{i}_S{j}`) | `mec_synthese_v29.py` | **5/5 REUSSI** |
| **3. Contradictions entre sources** | `mec_synthese_v29.py` | **5/5 REUSSI** |
| **4. Problèmes à contraintes multiples** (`RESOLU`) | `mec_resolution_v29.py` | **5/5 REUSSI** |
| **5. Problèmes insolubles / insuffisants / ambigus** | `mec_resolution_v29.py` | **5/5 REUSSI** |
| **6. Transferts inter-domaines** | `mec_transfert_v29.py` | **5/5 REUSSI** |
| **7. Transferts négatifs refusés** | `mec_transfert_v29.py` | **5/5 REUSSI** |
| **8. Questions transversales scellées SHA-256** | `mec_tests_v29.py` | **5/5 REUSSI** |

## 2. Trois cycles finaux complets

| Cycle | V29 | V28 | V27 | V26 | V25.1 | Anomalies |
|---|---|---|---|---|---|---|
| **Cycle 1** | **40/40** (2.12 ms) | **14/14** (1.60 ms) | **14/14** (3.27 ms) | **17/17** (6.74 ms) | **27/27** | 0 |
| **Cycle 2** | **40/40** (0.89 ms) | **14/14** (1.41 ms) | **14/14** (2.97 ms) | **17/17** (14.09 ms) | **27/27** | 0 |
| **Cycle 3** | **40/40** (1.22 ms) | **14/14** (2.17 ms) | **14/14** (4.88 ms) | **17/17** (9.80 ms) | **27/27** | 0 |

## 3. Commandes de reproduction

```bash
cd /home/user/MEC-LLM/V29_EXPERIMENTAL
python3 mec_tests_v29.py
python3 BASE_V28/mec_tests_v28.py
python3 BASE_V28/BASE_V27/mec_tests_v27.py
python3 BASE_V28/BASE_V27/BASE_V26/mec_tests_v26.py
python3 BASE_V28/BASE_V27/BASE_V26/BASE_V25_1/mec_tests_v25_1.py
sha256sum -c EMPREINTES_SHA256_V29.txt
```
