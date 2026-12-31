# HISTORIQUE DES CYCLES — BOUCLE FERMÉE V25

**Principe :** RECHERCHER → CONCEVOIR → IMPLÉMENTER → TESTER → ÉVALUER →
CORRIGER → RETESTER. Le rapport final n'est produit qu'après la clôture de
la boucle (3 cycles sans anomalie nouvelle).

**Critères d'arrêt fixés avant la campagne :** 35/35 tests, 7/7 expériences,
0 écart à l'évaluateur, 14/14 CONFORME, 3 cycles distincts sans anomalie,
aucune candidate auto-validée, V24 intacte.
**Budget :** 6 cycles maximum.

---

## CYCLE 1 — Première exécution complète

**Recherche :** architecture V24 copiée ; corrections F1/F2/F3c/F5 conçues
(R5 prioritaire, R6 symétrie, R7 négations sur règle explicite, R8 transitivité).
**Implémentation :** `mec_raisonnement.py` réécrit, `mec_induction.py`,
`mec_evaluateur_independant.py`, `mec_tests_corrections.py`, `mec_experiences.py`,
`mec_verification.py` créés ; 6 jeux de données.
**Tests :** 35 tests de corrections → 31/35 (3 échecs, 1 non concluant).
**Évaluation :** protocole complet → 4/6 expériences, évaluateur 10/11,
vérification 11/14.
**Anomalies :** 5 (A1–A5, voir `LIMITES_ET_ANOMALIES_V25.md`).
**Corrections :** double comptage, support, enregistrement des observations
de test, application des règles de propriété, comptage du journal.
**Retest :** suite complète rejouée.

## CYCLE 2 — Protocole complet après corrections

**Tests :** 35/35 corrections (ensemble, individuels, redémarrage).
**Expériences :** 7/7 (J1–J6 + validation humaine).
**Évaluateur indépendant :** 11/11 conformes, 0 écart.
**Vérification indépendante :** 14/14 CONFORME.
**Anomalies :** 0.

## CYCLE 3 — Vérifications distinctes

- 3.1 : les 35 tests exécutés **individuellement** → 35/35.
- 3.2 : évaluateur autonome sur J2 (recalcul sans l'inducteur) → conforme.
- 3.3 : intégrité de V24 (horodatages) → aucun fichier modifié.
- 3.4 : jeu d'induction **jamais vu** (rapaces/griffes) → HYPOTHESE correcte ;
  observations vides → 0 candidate inventée.
**Anomalies :** 0.

## CYCLE 4 — Vérifications distinctes

- 4.1 : reproductibilité — deux exécutions complètes comparées → résultats
  identiques hors horodatages (les empreintes SHA-256 hachent les dates des
  faits, donc varient légitimement ; les comptes sont identiques).
- 4.2 : cas adversariaux — que des négations → 0 candidate ; sans hiérarchie
  → INSUFFISANT ; observations dupliquées → aucun doublon.
- 4.3 : persistance — règle validée sauvegardée, rechargée après redémarrage,
  applicable (DEDUIT), et bloquée par F1 en présence d'une négation.
**Anomalies :** 0.

---

## CLÔTURE

3 cycles de validation distincts (2, 3, 4) sans anomalie nouvelle.
Critères de clôture satisfaits. Statut : **VALIDÉ SOUS RÉSERVE** (§H du rapport).
