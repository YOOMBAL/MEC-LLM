# RAPPORT DE PRÉPARATION D0 — ÉTAPE D (mission V61)

**Date** : 2026-12-29 · **Statut** : préparation uniquement — **aucune implémentation, aucun nouveau module (code), aucune modification de M11, du schéma C ou des attendus de test existants** (preuves en section 5). Ce rapport répond à l'« ADDENDUM OBLIGATOIRE » (5 précisions + point d'arrêt) et consolide le cahier des charges D v2.

---

## 1. Registre des modules (addendum §1)

### 1.1 Méthode de l'inventaire (réel, reproductible)

1. Lecture des **docstrings d'auto-déclaration** de chaque module V59/V60 (`head` de chaque fichier — les modules se déclarent eux-mêmes : « MEC-LLM V59 — Mnn : … »).
2. **grep `\bM<nn>\b`** sur tout le code V60 (`V60_EXPERIMENTAL/modules/*.py`) et sur la copie de référence (`V61_EXPERIMENTAL/BASE_V60/modules/*.py`).
3. Inventaire **AST** des modules V61 existants (classes, méthodes publiques, fonctions).
4. Confrontation avec le plan V61 validé (`PLAN_ARCHITECTURE_V61.md`) et avec l'audit V59 (`V59_EXPERIMENTAL/audits/RAPPORT_AUDIT_M12_V59.md` : « Auditeur : M12 (module distinct du moteur cognitif) », verdict OK, 15 contrôles).

### 1.2 Tableau du registre

| NUMÉRO | MODULE EXISTANT | RESPONSABILITÉ (auto-déclarée) | NOUVEAU NOM PROPOSÉ | COMPATIBILITÉ |
|---|---|---|---|---|
| Noyau | `mec_noyau_v60.py` | statuts, types, configuration (dont `analyse_linguistique: True # H (V60) — patrons M11`), utilitaires | `mec_noyau_v61.py` (**déjà créé, gelé**) | hérité ; intact |
| M01 | `mec_acquisition_cognitive_v60.py` | Acquisition cognitive | — (réutilisé tel quel) | intact |
| M02 | `mec_identification_concepts_v60.py` | Identité et conceptualisation | — (réutilisé tel quel) | intact |
| M03 | `mec_memoire_persistante_v60.py` | Mémoire persistante sur disque | `mec_memoire_persistante_v61.py` (**déjà créé**, corrections A–D, gelé) | hérité ; intacts V60 + A–D |
| M04 | `mec_consolidation_v60.py` | Consolidation des connaissances | — (étapes ultérieures) | intact |
| M05 | `mec_modelisation_v60.py` | Modélisation interne | — (étapes ultérieures) | intact |
| M06 | `mec_raisonnement_v60.py` | Raisonnement intégré (chaînage avant avec exceptions) | — (réutilisé tel quel) | intact |
| M07 | `mec_apprentissage_experientiel_v60.py` | Apprentissage expérientiel | — (étapes ultérieures) | intact |
| M08 | `mec_revision_v60.py` | Révision et correction | — (réutilisé tel quel ; promotion HYPOTHESE exclusivement ici) | intact |
| M09 | `mec_transfert_v60.py` | Transfert des connaissances | — (étapes ultérieures) | intact |
| M10 | `mec_planification_v60.py` | Planification cognitive | — (étapes ultérieures) | intact |
| **M11** | `mec_dialogue_explication_v60.py` | **Dialogue et explication** ; les « patrons M11 » (analyse linguistique V60) vivent dans la config du noyau — c'est la **référence linguistique + repli** de l'Étape D | **AUCUN — M11 reste INTACT** (référence comparée + repli si M13/M14/M15 s'abstiennent) | intact, jamais modifié |
| **M12** | `mec_auditeur_independant_v60.py` | **Auditeur indépendant** (DISTINCT du moteur ; audit V59 verdict OK) | **AUCUN — occupé. La v1 du cahier proposait M12 = perception : RETIRÉ** (collision documentée) | intact ; audité en fin d'étape comme en V59 |
| — (sans numéro) | `mec_garde_v60.py` | garde d'intégrité V60 | `mec_garde_v61.py` (**déjà créé**, gel + patrimoine) | hérité ; intacts tous deux |
| — (sans numéro) | `mec_structureur_v60.py` | Pont de structuration M01→M03 | — (réutilisé tel quel) | intact |
| **M13 (libre)** | — (0 occurrence dans le code) | — | `mec_m13_perception_v61.py` — **M13_perception** : tokenisation, morphologie, structures grammaticales | ne duplique pas M11 (référence + repli conservés) |
| **M14 (libre)** | — | — | `mec_m14_semantique_v61.py` — **M14_semantique** : syntaxe → rôles, construction REP | schema C inchangé ; baseline C conservée pour comparaison |
| **M15 (libre)** | — | — | `mec_m15_contexte_v61.py` — **M15_contexte** : coréférence intra/inter-phrases, salience | compteurs dédiés (addendum §3) |
| M16 (libre) | — | — | réservé **M16_composition** (Étape E) | plan V61 |
| M17 (libre) | — | — | réservé **M17_verificateur** (Étape E) | plan V61 |
| M18 (libre) | — | — | réservé **M18_neurone** (MLP numpy, scores uniquement) | plan V61 |
| M19 (libre) | — | — | réservé **M19_pipeline** (pipeline unique) | plan V61 ; jamais « bilan » |
| M20 (libre) | — | — | réservé **M20_bilan** (bilan de progrès) | plan V61 ; jamais « pipeline » |
| — (hors numérotation) | `mec_semantique_v61.py` | constructeur de RÉFÉRENCE Étape C (baseline) | conservé tel quel comme **baseline comparative** | jamais supprimé ni dégradé |
| — (hors numérotation) | `mec_validateur_semantique_v61.py` | validateur R1–R13 + comparateur D1–D7 | conservé tel quel ; équivalences figées (20/20) | testé à chaque jalon |

**Aucun numéro occupé n'est réutilisé.** M13–M20 : liberté vérifiée par grep (0 occurrence) ET réservés par le plan validé — les nouveaux fichiers portent le numéro dans leur nom (`mec_m13_perception_v61.py`…) pour rendre toute collision impossible.

## 2. Plan D0 détaillé (à exécuter sur GO — addendum §2)

1. **Rédaction indépendante** : ≥ 120 phrases inédites (cible 130 pour marge), rédigées sans exécuter aucun code, dans un fichier de rédaction horodaté ; journal de validation phrase par phrase (justification de l'interprétation retenue).
2. **Ventilation exigée** : D1 rôles (~20) · D2 négations (~18) · D3 quantités (~18) · D4 temps/chronologie (~15) · D5 coréférence intra+inter-phrases (~25, dont ≥ 15 phrases multi-phrases avec la liste de pronoms de l'addendum : il, elle, ils, elles, le, la, les, lui, leur, en, y, son, sa, ses, celui-ci, celle-ci, ce dernier) · D6 conditions/causes (~12) · D7 comparaisons/contexte (~12) · structures §6 (passif, inversion, dislocation, apposition, subordonnées, coordonnées, relatives, incises, négations à portée complexe, multi-événements, multi-participants — réparties transversalement, ≥ 2 cas chacune) · cas particuliers C (fautes, formulations inhabituelles, incomplètes, contradictions, ambiguës).
3. **Classification** : chaque phrase « à interprétation unique » ou « réellement ambiguë » (attendu ambigu = AMBIGU + candidats) ; les cas difficiles (longues, ambiguës, structures rares, multi-événements) subissent une **relecture de vérification indépendante** tracée, séparée de la rédaction.
4. **Gel du banc** : SHA-256 de chaque fichier + manifeste + **copie témoin externe** dans `sauvegardes/`. Après gel : **aucune modification**. Toute correction démontrée d'une erreur de construction : signalée séparément, ancienne version conservée, jamais utilisée pour améliorer rétroactivement les résultats (résultats avant/après publiés séparément ; seul le run final fait foi).
5. **Banc de développement** séparé, journalisé, jamais preuve.
6. **`JOURNAL_REGLES_M13M14M15.md`** initialisé ; **spécification de la représentation multi-énoncés** (état de dialogue : registre d'entités + salience + phrases précédentes) ; plan de tests détaillé. **Point de contrôle GO/NO-GO avant D1.**

## 3. Métriques prêtes (addendum §3 et §5 — définies avant toute implémentation)

- **Coréférence (6 compteurs)** : résolues correctes / ambiguës correctement conservées / inconnues correctement signalées / incorrectement résolues / erreurs de changement de référent / pertes de contexte entre phrases — chacun avec dénominateur exact et liste des cas ; aucune invention de référent en cas d'insuffisance d'informations.
- **Comparaison M14 vs baseline C** (mêmes données) : par dimension (D1–D7) et par catégorie de cas ; mesures : exactitude, erreurs (listées), abstentions, ambiguïtés (conservées vs arbitraires), **informations inventées (tolérance zéro, listées une à une)**, erreurs de coréférence, **régressions signalées même si le global monte**. **Une abstention correcte n'est jamais comptée comme une compréhension correcte d'une phrase déterminée** (taux publiés séparément).

## 4. Réponse au point d'arrêt (addendum §6)

- Addendum **intégré** au cahier des charges (v2 consolidée, même dossier) et au présent plan D0.
- **Aucune implémentation** : aucun module M13/M14/M15 créé, aucun code modifié (voir preuves §5).
- **M11 non modifié** (aucune écriture dans `V60_EXPERIMENTAL/` ou `BASE_V60/`).
- **Schéma C non modifié** (`SCHEMA_DONNEES_SEMANTIQUES_V61.json` : empreinte inchangée — 6d93c156…6bfc).
- **Attendus de test existants non modifiés** (aucun fichier de banc/test édité ; le futur banc d'évaluation sera créé à l'exécution D0, sur GO).
- Livrables fournis : cahier des charges D **consolidé** (`CAHIER_DES_CHARGES_ETAPE_D.md`, v2) + **le présent rapport de préparation D0**.

## 5. Preuves d'intégrité (vérifiées ce jour)

- Gel code V61 : 2026-12-29T13:10:16.081Z, 8 fichiers, `verifier_gel_v61` = **True** ; **aucun module gelé modifié depuis le gel** (re-hash comparé au manifeste : 0 divergence).
- BASE_V60 : **363/363 fichiers conformes**, 0 divergent (re-hash complet via `VERIF_BASE_V60.json`).
- Empreintes du jour : cahier v2 `4018176acf21642e894483019b9e40525cd7f705467d2fa0a796483317b44574` ; présent rapport `bf3cf1e54db534f02377be77c7a7492f32b4042328353cdd9b58c6b248457579`.

## 6. Ce que le GO autorisera (et ce qu'il n'autorisera pas)

**GO demandé pour D0 uniquement** : rédaction + gel du banc d'évaluation (≥ 120 phrases, protocole §2), banc de développement, journal des règles, spécification multi-énoncés, plan de tests — **aucun module, aucun code moteur**. Un point de contrôle GO/NO-GO séparé précédera D1 (implémentation de `mec_m13_perception_v61.py`).
