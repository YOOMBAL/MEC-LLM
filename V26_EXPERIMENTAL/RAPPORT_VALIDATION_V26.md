# RAPPORT DE VALIDATION — MEC-LLM V26

**Date** : 2026-12-28  
**Espace indépendant** : `/home/user/MEC-LLM/V26_EXPERIMENTAL/`  
**Version de référence** : `V25.1` (non modifiée).  
**Protection des historiques** : V24, V25, `V25_AUDIT_FINAL` et `V25_1_EXPERIMENTAL` **intacts**.  
**Décision finale** : **VALIDÉ SOUS RÉSERVE** *(capacités démontrées sur le périmètre expérimental français à motifs contrôlés ; la compréhension générale du français naturel ouvert n'est pas encore acquise)*.

---

## 1. Résultats des 5 expériences

| Expérience | Contenu | Résultat |
|---|---|---|
| **A. Acquisition** | Polysémie (`avocat` 2 sens), doublon, contradiction, incomplète, refus, hypothèse non promue | **5/5 REUSSI** |
| **B. Compréhension structurée** | 7 phrases françaises (appartenance, possession, négation, cause, implication, quantificateur, inconnu) | **7/7 REUSSI** *(après correction du pluriel `possèdent`)* |
| **C. Questions inédites** | Directe, relation, multi-sauts, négation bloquée, contradiction, ambiguïté, inconnue + audit de preuve | **7/7 REUSSI** |
| **D. Généralisation scellée** | Mémoire fermée intacte, 0 faux positif, précision 1.0, rappel 1.0, abstention 0.3333, invariant à la permutation | **3/3 REUSSI** |
| **E. Explications vérifiables** | Rejet d'une preuve inventée (règle inconnue + prémisse absente) | **1/1 REUSSI** |

## 2. Trois cycles finaux indépendants

| Cycle | Suite V26 (`mec_tests_v26.py`) | Non-régression V25.1 (`BASE_V25_1/mec_tests_v25_1.py`) | Anomalies |
|---|---|---|---|
| **Cycle 1** | **17/17** (12.03 ms) | **27/27** | 0 |
| **Cycle 2** | **17/17** (7.38 ms) | **27/27** | 0 |
| **Cycle 3** | **17/17** (6.76 ms) | **27/27** | 0 |

## 3. Ce qui fonctionne / limites

- **Fonctionne** : acquisition traçable avec historique, séparation des sens polysémiques, détection des contradictions et refus d'auto-promotion des hypothèses, extraction grammaticale sur motifs français définis, questionnement traçable avec audit des preuves, généralisation scellée SHA-256 invariante à l'ordre.
- **Fonctionne partiellement / limites** : `mec_comprehension_v26.py` repose sur des motifs grammaticaux déterministes (ne couvre pas encore le français libre, les tournures complexes, ni la coréférence pronominale).
- **Non testé** : corpus massif de français naturel, ambiguïtés contextuelles multi-phrases.

## 4. Commandes de reproduction

```bash
cd /home/user/MEC-LLM/V26_EXPERIMENTAL
python3 mec_tests_v26.py
python3 BASE_V25_1/mec_tests_v25_1.py
sha256sum -c EMPREINTES_SHA256_V26.txt
```
