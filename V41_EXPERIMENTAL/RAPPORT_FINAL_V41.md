# RAPPORT FINAL — MEC-LLM V41 (TEXTES SUIVIS & DOCUMENTS MULTI-PARAGRAPHES)

**Date** : 2026-12-28  
**Espace indépendant** : `/home/user/MEC-LLM/V41_EXPERIMENTAL/`  
**Protection des historiques** : V24 à V40 **intacts et non modifiés** (`EMPREINTES_BASE_V40.txt` : 7 entrées).  
**Décision finale** : **VALIDÉ SOUS RÉSERVE** *(capacités démontrées sur 100 tests couvrant segmentation, localisation `doc:P:S`, discours explicite, coréférence inter-phrases, mémoire documentaire, raisonnement multi-passages et contradictions inter-documents)*.

---

## 1. Trois cycles finaux complets (V25.1 → V41 — 17 versions)

- **Cycle 1** : `100/100` (V41, 2.8 ms) + `100/100` (V40/V39/V38/V37) + `90/90` (V36) + `80/80` (V35/V34/V33) + `70/70` (V32) + `60/60` (V31) + `50/50` (V30) + `40/40` (V29) + `14/14` (V28/V27) + `17/17` (V26) + `27/27` (V25.1) — **0 anomalie**.
- **Cycle 2** : `100/100` (V41, 3.91 ms) — **0 anomalie**.
- **Cycle 3** : `100/100` (V41, 2.67 ms) — **0 anomalie**.

## 2. Commandes de reproduction

```bash
cd /home/user/MEC-LLM/V41_EXPERIMENTAL
python3 mec_tests_v41.py
python3 BASE_V40/mec_tests_v40.py
sha256sum -c EMPREINTES_SHA256_V41.txt
```
