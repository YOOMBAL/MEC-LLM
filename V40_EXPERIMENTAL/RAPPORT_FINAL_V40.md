# RAPPORT FINAL — MEC-LLM V40 (SÉMANTIQUE & GRAMMAIRE COMPOSITIONNELLES)

**Date** : 2026-12-28  
**Espace indépendant** : `/home/user/MEC-LLM/V40_EXPERIMENTAL/`  
**Protection des historiques** : V24 à V39 **intacts et non modifiés** (`EMPREINTES_BASE_V39.txt` : 9 entrées).  
**Décision finale** : **VALIDÉ SOUS RÉSERVE** *(capacités compositionnelles démontrées sur 100 tests / 10 catégories incluant l'aller-retour sens → phrase → sens ; la section 7+ du prompt ayant été tronquée, la couverture syntaxique complète et les jeux externes à l'aveugle restent à finaliser)*.

---

## 1. Résultats des 100 tests V40

| Catégorie | Objet | Résultat |
|---|---|---|
| **ROL** (`ROL.01–10`) | Distinction agent / patient (rôles inversés) | **10/10 REUSSI** |
| **NEG** (`NEG.01–10`) | Négations explicites | **10/10 REUSSI** |
| **MOD** (`MOD.01–10`) | Modalités (`POSSIBLE`, `OBLIGATION`) | **10/10 REUSSI** |
| **CAU** (`CAU.01–10`) | Destinataire & subordonnées causales | **10/10 REUSSI** |
| **GRM** (`GRM.01–10`) | Structures non reconnues (`NON_RECONNU`) | **10/10 REUSSI** |
| **CON** (`CON.01–10`) | Réseau conceptuel & relations typées | **10/10 REUSSI** |
| **NOU** (`NOU.01–10`) | Formulations inédites sans sur-généralisation | **10/10 REUSSI** |
| **GEN** (`GEN.01–10`) | Génération compositionnelle vérifiable | **10/10 REUSSI** |
| **RND** (`RND.01–10`) | Cycle aller-retour sens → phrase → sens | **10/10 REUSSI** |
| **AUD** (`AUD.01–10`) | Auditeur indépendant & SHA-256 | **10/10 REUSSI** |

## 2. Trois cycles finaux complets (V25.1 → V40 — 16 versions)

- **Cycle 1** : `100/100` (V40, 2.81 ms) + `100/100` (V39) + `100/100` (V38) + `100/100` (V37) + `90/90` (V36) + `80/80` (V35/V34/V33) + `70/70` (V32) + `60/60` (V31) + `50/50` (V30) + `40/40` (V29) + `14/14` (V28/V27) + `17/17` (V26) + `27/27` (V25.1) — **0 anomalie**.
- **Cycle 2** : mêmes résultats (`100/100` V40, 2.85 ms) — **0 anomalie**.
- **Cycle 3** : mêmes résultats (`100/100` V40, 4.31 ms) — **0 anomalie**.

## 3. Commandes de reproduction

```bash
cd /home/user/MEC-LLM/V40_EXPERIMENTAL
python3 mec_tests_v40.py
python3 BASE_V39/mec_tests_integres_v39.py
sha256sum -c EMPREINTES_SHA256_V40.txt
```
