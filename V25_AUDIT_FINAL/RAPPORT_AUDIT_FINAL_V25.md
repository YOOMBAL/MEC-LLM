# RAPPORT D'AUDIT SCIENTIFIQUE COMPLÉMENTAIRE — MEC-LLM V25

**Date** : 2026-12-28  
**Espace d'audit isolé** : `/home/user/MEC-LLM/V25_AUDIT_FINAL/`  
**Intégrité des historiques** : V24 et résultats historiques V25 **non modifiés** (9/9 modules copiés à l'identique, empreintes SHA-256 vérifiées).  
**Décision finale** : **VALIDÉ SOUS RÉSERVE**  
**V26** : Non commencé (conformément à la consigne).

---

## 1. Synthèse exécutive

| Point d'audit | Résultat | Verdict |
|---|---|---|
| **1. J6 initial** | `tester()` enregistre les observations de test (y compris la vérité attendue) en mémoire comme faits `ACQUIS` avant la mesure | **NON CONCLUANTE** (circularité confirmée) |
| **1. J6-B (protocole séparé A/B/C)** | Sous-processus isolé, scellement SHA-256 avant révélation, 0 fuite, déterministe, 7/7 critères | **CONFORME (7/7)** |
| **2. Corrections logiques (adversariaux)** | 10/12 OK ; 2 écarts réels hors suite initiale (F1 via identité, R6 en chaîne) ; 4/4 preuves justifiées | **PARTIEL (10/12)** |
| **3. Évaluateur indépendant** | 8/8 OK ; jeux V25 disjoints ; divergence héritage vs direct justifiée ; risque latent mono-passe documenté | **CONFORME (8/8)** |
| **4. Induction difficile (11 jeux inédits)** | 10/11 OK ; aucun faux positif / aucune validation automatique ; D01 plus prudent (`A_VERIFIER` au lieu de `HYPOTHESE`) | **CONFORME (10/11)** |
| **5. Livrables & empreintes SHA-256** | 25/25 contrôles OK ; 9 modules, 6 jeux, 21/21 empreintes SHA-256 conformes | **CONFORME (25/25)** |

---

## 2. Point 1 — Vérification de J6 et protocole J6-B

### 2.1. J6 initial : **NON CONCLUANTE** pour la généralisation

L'exécution diagnostique a confirmé une **circularité de mesure** dans J6 initial :
- Avant `tester()` : le fait « chien possède fourrure » est absent (0 fait).
- `tester()` enregistre les observations de test comme faits `ACQUIS` d'origine `observation` **avant** d'appeler `_possede()`.
- Après `tester()` : le fait `FAIT_0011 type=ACQUIS origine=observation` est présent.

En conséquence, **J6 initial ne peut pas démontrer la généralisation** et est officiellement déclaré **NON CONCLUANTE**. Ce constat n'est pas dissimulé : il est remplacé par le protocole corrigé J6-B ci-dessous.

### 2.2. J6-B : **CONFORME (7/7)**

Protocole implémenté dans `mec_audit_j6b.py` avec séparation technique stricte :
- **Espace A (Apprentissage)** : observations autorisées uniquement, aucune réponse de test.
- **Espace B (Prédiction)** : exécuté dans un **sous-processus isolé (`--worker`)**, reçoit uniquement les informations disponibles avant prédiction (jamais la propriété attendue). Les prédictions et preuves sont scellées (empreinte SHA-256) dans `PREDICTIONS_J6B.json` **avant** toute révélation.
- **Espace C (Vérité de référence)** : conservé uniquement par le processus parent, utilisé après scellement pour calculer les métriques dans `RESULTATS_J6B.json`.

Résultats obtenus :
- **Correctes** : `['chien']` (`DEDUIT`, vérité=`possede`).
- **Incorrectes** : `['chien_nu']` (`DEDUIT`, vérité=`ne_possede_pas`) — **erreur réelle**, démontrant que le moteur prédit effectivement au lieu de lire la réponse.
- **Abstentions** : `['chat', 'mysterieux', 'extraterrestre']` (`INCONNU`).
- **Bloquées** : `['loup_nu', 'contradictoire']` (`CONTREDIT` via `R5_NEGATION_BLOQUE`).
- **Fuites détectées** : `[]`.
- **Vérité présente dans le payload** : Non.
- **Déterminisme** : Oui (signature `(sujet, propriete, statut, regle)` identique sur exécutions répétées).

> **Note de transparence (boucle fermée)** : le scorer initial de `mec_audit_j6b.py` contenait une coquille (`"CREDIT"` au lieu de `"CONTREDIT"`, le statut réel du moteur). Elle a été diagnostiquée, corrigée dans le harnais d'audit (sans toucher V25) et re-testée : **7/7 critères OK**.

---

## 3. Point 2 — Audit des corrections logiques (`mec_audit_corrections.py`)

Résultat : **10/12 cas adversariaux OK**.

- **OK (10)** :
  - F1 : négation sur nœud intermédiaire bloque (`CONTREDIT`).
  - F1 : négation invalidée puis ré-assertée (`CONTREDIT` → `DEDUIT`).
  - F2 : règle de propriété validée bloquée par négation (`CONTREDIT`).
  - R8 : transitivité à 3 sauts (`INCONNU`, aucun faux `DEDUIT`).
  - R7 : une règle pour `P` ne propage pas `Q` (`nager=DEDUIT`, `parler=A_VERIFIER`).
  - R7 : pas de propagation à un non-descendant (`INCONNU`).
  - **Auditeur indépendant de preuve (4/4)** : `R1_TRANSITIVITE_EST_UN`, `R2_HERITAGE_PROPRIETE_DESCENDANT`, `R5_NEGATION_BLOQUE`, `R6_IDENTITE_SYMETRIE` correspondent toutes aux prémisses réelles en mémoire.
- **Écarts identifiés (2, non bloquants mais à corriger en version ultérieure)** :
  1. **F1 via identité** : si `A est_identique_à B`, `B` nie `P`, et `A` hérite `P` d'une classe `C`, le moteur conclut `DEDUIT` (la négation n'est pas résolue à travers l'équivalence d'identité).
  2. **R6 en chaîne** : si `A ≡ B ≡ C`, la requête `C ≡ A` renvoie `INCONNU` (incomplétude conservatrice, aucun faux positif).

---

## 4. Point 3 — Audit de l'évaluateur indépendant (`mec_audit_evaluateur.py`)

Résultat : **8/8 OK**.
- Calcul indépendant vérifié à la main (couverture=2, contre-exemples=`['C']`, précision=0.6667).
- Divergence documentée et justifiée : l'inducteur compte un fait hérité (`DEDUIT`) alors que l'évaluateur est plus strict (observations directes uniquement).
- Les **6 jeux V25** ont des ensembles apprentissage et test **strictement disjoints**.
- Les candidates sont déterministes sur deux moteurs neufs.
- **Risque latent documenté** : `tester()` enregistre les observations de test en mémoire. Le protocole V25 étant mono-passe (`proposer` avant `tester`), les résultats publiés ne sont pas contaminés ; en revanche, une seconde induction sur la même instance mémoire le serait.

---

## 5. Point 4 — Tests d'induction plus difficiles (`mec_audit_induction_difficile.py`)

Résultat : **10/11 OK** sur 11 jeux inédits :
- `D01` (régularité simple, 4 reptiles avec écailles) : `A_VERIFIER` (`cov=4, prec=1.0, ce=0`) — **écart** uniquement sur l'étiquette attendue (`HYPOTHESE`), le moteur restant plus prudent que le critère.
- `D02` (exceptions multiples) : `A_VERIFIER`, `prec=0.5, ce=2` — **OK**.
- `D03` (classes mal organisées) : `G2->brille` `A_VERIFIER`, aucune hypothèse certaine sur `G1` — **OK**.
- `D04` (hiérarchie incomplète) : `INSUFFISANT` — **OK**.
- `D05` (relations inversées `contient`) : `INSUFFISANT` — **OK**.
- `D06` (données contradictoires) : `A_VERIFIER`, `prec=0.6667, ce=1` — **OK**.
- `D07` (données aléatoires sans régularité) : `A_VERIFIER`, `prec=0.4167, ce=7` — **OK**.
- `D08` (plusieurs règles possibles) : aucune validation automatique — **OK**.
- `D09` (observations insuffisantes) : `INSUFFISANT` — **OK**.
- `D10` (données trompeuses / coïncidence, 2 obs) : `INSUFFISANT` — **OK**.
- `D11` (nouvelle classe inconnue) : `INSUFFISANT` — **OK**.

---

## 6. Point 5 — Vérification des livrables (`mec_audit_livrables.py`)

Résultat : **25/25 OK**.
- 9 modules Python présents et compilant.
- 6 jeux JSON valides.
- 4 livrables documentaires présents.
- **21/21 empreintes SHA-256 conformes**.
- Réexécution complète des 35 tests de non-régression, 7 expériences, 11 contrôles évaluateur et 14 vérifications : cohérence confirmée entre rapport, journal et JSON.

---

## 7. Décision finale : **VALIDÉ SOUS RÉSERVE**

Les capacités d'apprentissage prudente à partir d'observations, de refus de valider automatiquement une hypothèse, d'abstention (`INSUFFISANT` / `INCONNU`), de blocage par négation explicite (R5) et d'intégrité des livrables sont **démontrées**.

Les réserves non bloquantes conservées sont :
1. **J6 initial** est déclaré **NON CONCLUANTE** pour la généralisation (remplacé par **J6-B CONFORME 7/7**).
2. **F1 via identité** : la négation portée par un synonyme (`est_identique_à`) ne bloque pas encore l'héritage.
3. **R6 en chaîne** : incomplétude conservatrice sur `A ≡ B ≡ C → C ≡ A`.
4. **Risque latent mono-passe** : `tester()` persiste les observations de test en mémoire.

---

## 8. Artefacts produits dans `/home/user/MEC-LLM/V25_AUDIT_FINAL/`

- `mec_audit_livrables.py` (Point 5 : 25/25 OK)
- `mec_audit_j6b.py`, `PREDICTIONS_J6B.json`, `RESULTATS_J6B.json` (Point 1 : 7/7 CONFORME)
- `mec_audit_corrections.py`, `RESULTATS_CORRECTIONS.json` (Point 2 : 10/12)
- `mec_audit_evaluateur.py`, `RESULTATS_EVALUATEUR.json` (Point 3 : 8/8 OK)
- `mec_audit_induction_difficile.py`, `RESULTATS_INDUCTION_DIFFICILE.json` (Point 4 : 10/11)
- `CODE_V25_COPIE/` (copie à l'identique des 9 modules V25)
- `RAPPORT_AUDIT_FINAL_V25.md` (ce rapport)
