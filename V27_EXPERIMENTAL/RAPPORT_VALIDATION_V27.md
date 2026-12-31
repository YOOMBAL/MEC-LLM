# RAPPORT DE VALIDATION — MEC-LLM V27

**Date** : 2026-12-28  
**Espace indépendant** : `/home/user/MEC-LLM/V27_EXPERIMENTAL/`  
**Protection des historiques** : V24, V25, `V25_AUDIT_FINAL`, `V25_1_EXPERIMENTAL` et `V26_EXPERIMENTAL` **intacts**.  
**Décision finale** : **VALIDÉ SOUS RÉSERVE** *(capacités démontrées sur le périmètre expérimental défini : paraphrases ciblées, anaphores de base et désambiguïsation lexicale ; la compréhension générale du français naturel ouvert n'est pas encore atteinte)*.

---

## 1. Résultats par capacité

| Capacité | Tests | Résultat | Statut |
|---|---|---|---|
| **Paraphrases et équivalence** | `PARA.1` → `PARA.4` | **4/4** | **Réussi** |
| **Coréférence et contexte** | `COR.1` → `COR.4` | **4/4** | **Réussi** |
| **Polysémie contextuelle** | `POL.1` → `POL.4` | **4/4** | **Réussi** |
| **Texte inédit scellé (SHA-256)** | `TEXTE.1` → `TEXTE.2` | **2/2** | **Réussi** |

## 2. Trois cycles finaux indépendants

| Cycle | Suite V27 (`mec_tests_v27.py`) | Non-régression V26 | Non-régression V25.1 | Anomalies |
|---|---|---|---|---|
| **Cycle 1** | **14/14** (2.64 ms) | **17/17** (8.01 ms) | **27/27** | 0 |
| **Cycle 2** | **14/14** (2.65 ms) | **17/17** (6.95 ms) | **27/27** | 0 |
| **Cycle 3** | **14/14** (2.66 ms) | **17/17** (6.37 ms) | **27/27** | 0 |

## 3. Limites explicites

- Les paraphrases et le lexique de genre/polysémie reposent sur des ressources limitées et explicites.
- La compréhension du français libre arbitraire, des subordonnées complexes et des textes longs reste un objectif futur (**V28** non commencée).

## 4. Commandes de reproduction

```bash
cd /home/user/MEC-LLM/V27_EXPERIMENTAL
python3 mec_tests_v27.py
python3 BASE_V26/mec_tests_v26.py
python3 BASE_V26/BASE_V25_1/mec_tests_v25_1.py
sha256sum -c EMPREINTES_SHA256_V27.txt
```
