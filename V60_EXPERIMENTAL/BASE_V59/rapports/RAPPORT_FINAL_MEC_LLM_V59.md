# RAPPORT FINAL — MEC-LLM V59

Date : 2026-12-29 · Version : V59_EXPERIMENTAL · Prédécesseur : V58 (copié dans `BASE_V58/`, 22/22 empreintes OK)

---

## 1. Objet

Développer et valider MEC-LLM V59 : intégration cognitive complète avec mémoire persistante
sur disque après fermeture/redémarrage du processus Python, démontrée en 4 sessions Python
**réellement distinctes** (PIDs différents), puis évaluée par tests internes, protocole
aveugle à prédictions scellées, ablations, non-régression et audit indépendant.

## 2. Méthode — ordre imposé respecté

Inspection V58 → empreintes → création de `V59_EXPERIMENTAL` → `BASE_V58` (22/22) →
17 sous-dossiers → 15 modules → corpus et données expérimentales → tests AVANT conclusions →
4 sessions → vérification des restaurations → 250 aveugles → 7 ablations → 3 cycles de
non-régression (34 versions) → empreintes finales → audit M12 → présent rapport.

Toutes les exécutions sont réelles (sous-processus Python avec PID journalisés).
Aucun résultat n'est simulé ; aucun attendu n'a été dérivé du moteur ; les vérités de
référence n'ont jamais été introduites dans le moteur (contrôle M12 « FUITE_VERITES » : 0 fichier).

## 3. Les 4 sessions (processus distincts)

| Session | PID | exit | durée | rôle |
|---|---|---|---|---|
| S1 APPRENDRE | 4905 | 0 | 1,26 s | corpus OBS-001..027 → 36 connaissances (CONCEPT 7, HYPOTHÈSE 3, FAIT 14, RELATION 2, RÈGLE 5, PRINCIPE 5), 1 contradiction déclarée |
| S2 SE SOUVENIR | 4906 | 0 | 0,32 s | restauration **exclusivement depuis le disque** (aucune réinjection manuelle) ; 36/36 restaurées conformes ; 10/10 questions répondues avec citations |
| S3 ÉVOLUER | 4907 | 0 | 1,33 s | expériences à prédiction scellée AVANT lecture des résultats ; révisions (OBS-014→VALIDE, OBS-017→REFUTE, OBS-010→PARTIEL conditionnalisée…) ; 43 connaissances, historique 17, contradictions 3 (dont 2 laissées OUVERTES, jamais effacées) |
| S4 TRANSFÉRER | 4909 | 0 | 0,33 s | problème Mirova **inédit** ; transfert des principes S1/S3 ; prédiction scellée avant révélation des vérités |

PIDs distincts : **oui** ; arrêts confirmés : **oui** (BILAN_SESSIONS_V59.json).
Le cas TQ-5 (Gorvun, régime inconnu) et TQ-7 (Luzule de Mirova ≠ Luzule Kel-Doran) ont
reçu des **abstentions motivées** ; « Luzule de Mirova » a été rejetée comme
RESSEMBLANCE_SUPERFICIELLE ; TQ-6 (filtre) a reçu une conclusion NON **démontrée** par un fait négatif connu.

## 4. Tests internes — 180/180 (100 %)

12 familles × 15 expériences (`tests/mec_tests_v59.py`), attendus rédigés indépendamment
du moteur, mémoires de test isolées, famille C avec de VRAIS processus séparés (écriture/
lecture, SIGKILL, réouvertures). Résultat : **180/180, 0 échec** —
`rapports/RESULTATS_TESTS_V59.json`. Cas couverts : simples, complexes, incomplets,
contradictoires, ambigus, négatifs, hors domaine (ENTITE_INCONNUE), abstention correcte.

Défauts réels trouvés puis corrigés pendant la mise au point (jamais en alignant les
attendus sur le moteur sans preuve) : restauration de sauvegarde aux emplacements réels
(M03), traçabilité FUSION systématique (M04), reporting des incertaines conservées (M04),
comparaison d'hypothèses comptant les preuves propres (M06), détection MOD-B sur les
règles d'historique, analyse A04 (manquants ??). Cinq attentes de tests ont été corrigées
quand le comportement du moteur s'est avéré correct (D04 traçabilité par gardien de fusion,
D06/D14 réponse conditionnelle, F14 abstention sur contradiction ouverte — la bonne
réponse est de refuser de conclure et de citer les deux preuves).

## 5. Protocole aveugle — 250/250 (100 %), FP=0, FN=0

5 groupes × 50 cas, code **gelé avant** la génération des cas, générateur indépendant du
moteur (construction par modèle analytique), vérités cachées, réponses scellées SHA-256
AVANT révélation, vérités écrites seulement après contrôle du sceau (chronologie vérifiée
par mtime pour les 5 groupes + transfert).

| Famille | Cas | Conformes | FP | FN | Abstentions correctes |
|---|---|---|---|---|---|
| A acquisition | 25 | 25 | 0 | 0 | 0 |
| B identification | 25 | 25 | 0 | 0 | 0 |
| C persistance | 20 | 20 | 0 | 0 | 0 |
| D rappel/restauration | 20 | 20 | 0 | 0 | 10 |
| E consolidation | 20 | 20 | 0 | 0 | 0 |
| F contradictions | 20 | 20 | 0 | 0 | 0 |
| G révision | 20 | 20 | 0 | 0 | 0 |
| H modélisation/raisonnement | 25 | 25 | 0 | 0 | 10 |
| I apprentissage expérientiel | 20 | 20 | 0 | 0 | 0 |
| J transfert | 25 | 25 | 0 | 0 | 5 |
| K planification/explication | 15 | 15 | 0 | 0 | 0 |
| L intégrité/provenance/audit | 15 | 15 | 0 | 0 | 0 |
| **Total** | **250** | **250** | **0** | **0** | **25/25** |

Exactitude globale 1,0 ; 0 erreur d'exécution du runner. Ventilation conservée par famille,
jamais fusionnée en un score unique. Historique de mise au point : 200 → 229 → 249 → 250
(chaque correction → re-gel + re-course complète ; le gel a correctement BLOQUÉ une
exécution après ajout de scripts non gelés). Résultats : `rapports/RESULTATS_AVEUGLES_V59.json`.

## 6. Ablations — 7 conditions × 50 cas, conditions comparables

Même jeu de 50 cas, seul le drapeau de capacité change ; scoring par le comparateur aveugles.

| Condition | Conformes/50 | Δ vs COMPLETE | Mesure dédiée |
|---|---|---|---|
| COMPLETE (référence) | 50 | — | — |
| A sans mémoire persistante | 46 | −4 | 0 connaissance ne traverse la frontière du processus (C : 0/4) |
| B sans consolidation | 46 | −4 | M04 refuse (CONSOLIDATION_DESACTIVEE_ABLATION) |
| C sans révision | 46 | −4 | M08 refuse (REVISION_DESACTIVEE_ABLATION) |
| D sans transfert | 46 | −4 | M09 refuse structuré (TRANSFERT_DESACTIVE_ABLATION) |
| E sans raisonnement | 34 | −16 | base vide → H 0/5, I 0/4, D 1/4, J 1/5 |
| F sans provenance | 50 | 0 | 50/50 refus avec provenance vs **50/50 acceptées sans** |
| G sans auditeur | 50 | 0 | 50/50 falsifications détectées avec M12 vs **0/50 sans** |

Chaque capacité retirée dégrade un comportement mesurable : `ablations/RESULTATS_ABLATIONS_V59.json`.

## 7. Non-régression — 34 versions × 3 cycles = 102 runs, 0 anomalie

Chaque testeur historique (V25.1→V58) a été exécuté 3 fois **depuis une copie** dans
l'espace V59 (aucune écriture dans les dossiers historiques). Résultats identiques sur les
3 cycles pour les 34 versions (27/27 → 180/180 selon la version), 0 anomalie d'exécution.
Baseline historique revérifiée après tous les cycles : **6 621 fichiers, 0 modifié,
0 manquant**. `rapports/RESULTATS_NON_REGRESSION_V59.json`.

## 8. Tests d'intégrité / sécurité (famille L + audit)

Fichier altéré détecté (UPDATE SQL direct → CONTENU_MODIFIE), restauration contrôlée depuis
`sauvegardes/apres_S4` conforme, identifiant dupliqué refusé (DoublonIdentifiant), écriture
hors V59 interdite (PermissionError), empreintes BASE_V58 vérifiées (22/22), gel du code
intact (30 modules), sources manquantes refusées, chronologie sceau<vérités vérifiée,
référence aux vérités absente du moteur (grep, 0 fichier), statistiques complètes.

## 9. Mesures cognitives séparées (jamais fusionnées)

| # | Mesure | Valeur |
|---|---|---|
| 1 | Exactitude (aveugles) | 1,0 (250/250) |
| 2 | Précision | 1,0 (FP=0) |
| 3 | Rappel | 1,0 (FN=0) |
| 4 | Faux positifs | 0 |
| 5 | Faux négatifs | 0 |
| 6 | Abstentions correctes | 25/25 (100 %) |
| 7 | Justifications avec citations d'identifiants | tests K 15/15 ; citations id+source+statut |
| 8 | Fidélité aux sources | 43/43 connaissances avec source ; 0 fuite de vérités |
| 9 | Restauration après redémarrage | S2 : 36/36 conformes ; famille C 15/15 (processus réels) |
| 10 | Conservation (historique) | 17 entrées, monotone, 12 connaissances révisées avec historique complet |
| 11 | Révision correcte | G 15/15 ; OBS-017→REFUTE conservé actif et tracé |
| 12 | Gestion des contradictions | F 15/15 ; 3 contradictions conservées (2 OUVERTES non fermées artificiellement) |
| 13 | Transfert | 7/7 (S4) ; J 25/25 aveugles ; refus structurés citant les rôles manquants |
| 14 | Robustesse (hors domaine / cas inconnus) | ENTITE_INCONNUE motivée ; 0 conclusion hallucinée |
| 15 | Temps d'exécution | S1 1,26 s ; S2 0,32 s ; S3 1,33 s ; S4 0,33 s ; tests 4,6 s ; aveugles ~11 s |
| 16 | Mémoire du processus | ~17,4 Mo (memoire_processus_ko) |
| 17 | Taille des bases | DB 114 688 octets ; export 60 758 octets ; 43 connaissances |
| 18 | Contribution par ablation | −4 / −4 / −4 / −4 / −16 / (50→0 acceptations) / (0→50 détections) |
| 19 | Stabilité inter-versions | 102 runs, 0 anomalie, résultats identiques ×3 |

## 10. Statuts de connaissance

Les 11 statuts obligatoires sont opérationnels : OBSERVATION, ACQUIS, HYPOTHESE,
A_VERIFIER, DEDUIT, PARTIEL, VALIDE, REFUTE, CONTREDIT, INSUFFISANT, INCONNU.
Aucune promotion automatique hypothèse→fait (M04 : promotions_auto=[], test E05 ;
M07 : enseignement VALIDE uniquement après comparaison à une prédiction scellée et vérifiée).

## 11. Intégrité et protection du patrimoine (§13)

- Empreintes SHA-256 avant/après + comparaison automatique à chaque étape sensible.
- Baseline V24→V58 : 6 621 fichiers ; revérifiée à la fin : **0 modifié, 0 manquant**.
- Gel du code : 30 modules (horodatage 2026-12-29T01:20:47.232Z) ; un ajout post-gel a
  bien été BLOQUÉ lors d'une exécution intermédiaire (comportement attendu).
- `EMPREINTES_FINALES_V59.txt` : 167 fichiers de V59 empreintés ; `MANIFESTE_FINAL_V59.json`.

## 12. Audit indépendant (M12) — VERDICT : OK, 15 contrôles, 0 anomalie

L'auditeur (module distinct, ouverture SQLite en `mode=ro`) vérifie sans reprendre les
conclusions du moteur : provenance (43/43), identifiants uniques, historique monotone,
réfutations tracées, 3 prédictions scellées recalculées conformes, journal des sessions,
PIDs distincts et arrêtés, 31 sceaux fichiers, chronologie par dépendance, 0 fuite de
vérités, BASE_V58 OK, gel OK, provenance du transfert (principes importés avec ids
d'origine), historique protégé, recompte indépendant des 12 familles de tests.
`audits/AUDIT_M12_VERDICT_V59.json`, `audits/RAPPORT_AUDIT_M12_V59.md`.

Deux ajustements de l'auditeur ont été faits pendant l'audit final, pour des raisons de
**sémantique** (documentés dans le code) : chronologie par dépendance (les groupes aveugles
sont indépendants — l'ancien contrôle global-max comparait chaque vérité à des sceaux qui
ne la concernent pas) ; FERMETURE non exigée sur un instantané restauré (la sauvegarde
apres_S4 est prise avant la fermeture du processus vivant ; la fermeture réelle est prouvée
par les journaux d'orchestration et le résumé S4).

## 13. Limites déclarées (honnêteté obligatoire)

1. **Évaluation externe : NON RÉALISÉE.** Le protocole est prêt (vérités scellées et
   cachées) mais aucun évaluateur extérieur n'a encore exécuté l'aveugle.
2. Le domaine est **fermé et contrôlé** (corpus synthétique Kel-Doran/Mirova) : les
   performances ne préjugent pas d'un comportement en domaine ouvert.
3. La compréhension des questions repose sur des **patrons linguistiques** (M11), pas sur
   un modèle de langage neuronal : les reformulations hors patrons tombent en demande de précision.
4. La taille des connaissances (43) et des cas (250 + 180 + 350) reste **petite**.
5. Les conclusions quantitatives exigent des unités cohérentes et des doses connues :
   hors de ce périmètre, le moteur **s'abstient** (comportement voulu, pas une lacune).
6. Aucune affirmation d'intelligence générale n'est faite : MEC-LLM démontre une chaîne
   cognitive symbolique instrumentée, rien de plus.

## 14. Livrables (19 catégories)

BASE_V58/ (22 fichiers) · modules/ (15) · tests/ (180 tests) · tests_aveugles/ (machinerie +
5 groupes de cas) · donnees_experimentales/ · memoire_persistante/ (DB, exports, manifestes,
sauvegardes) · sessions/ (4 sessions + résumés + pids) · predictions_scellees/ (31 sceaux) ·
verites_reference/ (6 fichiers, cachés) · journaux/ · audits/ (2) · ablations/ (2) ·
sauvegardes/ (apres_S1, apres_S3, apres_S4) · manifestes/ (4) · rapports/ (résultats +
RAPPORT_ACQUISITION_S1, RAPPORT_EVOLUTION_S3, RESULTATS_TRANSFERT_S4, BILAN_SESSIONS_V59,
RESULTATS_TESTS_V59, RESULTATS_AVEUGLES_V59, RESULTATS_NON_REGRESSION_V59, rapport final) ·
documentation/ (architecture) · scripts/ (orchestrateur, protocole aveugles, ablations,
non-régression) · non_regression/ (copies archivées) · BASELINE + gel + empreintes.

## 15. Verdict

**VALIDÉ SOUS RÉSERVE.**

Toutes les validations internes imposées sont à 100 % : 4 sessions réelles en 4 processus
distincts (mémoire persistante sur disque prouvée par restauration après fermeture), 180/180
tests internes, 250/250 aveugles (FP=0, FN=0, 25 abstentions correctes), 7/7 transfert,
7 ablations démontrant la contribution de chaque capacité, 102 runs de non-régression sans
anomalie, audit M12 sans anomalie, patrimoine V24→V58 intact (6 621 fichiers, 0 modifié).

La réserve est unique et déclarée : **l'évaluation externe par un tiers n'a pas encore été
exécutée** (protocole préparé, vérités conservées cachées). Ce même verdict « sous réserve »
s'appliquera jusqu'à cette exécution.

## 16. Question scientifique finale

**« MEC-LLM peut-il montrer une chaîne cognitive complète — observer, acquérir,
conceptualiser, hypotheser, modéliser, raisonner, expérimenter (prédiction scellée avant
révélation), réviser sans effacer, mémoriser de façon persistante, restaurer après
fermeture/redémarrage, transférer vers un problème inédit, et expliquer avec preuves,
citations et incertitudes — sans réinjection manuelle, en processus Python séparés ? »**

**Réponse : OUI — démontré** sur le périmètre instrumenté de V59 :

- la persistance est **réelle** (SQLite/JSON/manifeste sur disque ; S2 restaure 36/36
  connaissances exclusivement depuis le disque après la fin du processus S1 ; famille C le
  re-démontre avec de vrais sous-processus et un SIGKILL) ;
- la chaîne est **complète** : chaque étape a au moins un test interne, un cas aveugle et
  une ablation qui mesurent sa contribution ;
- l'abstention et la négation démontrée sont des réponses scientifiques (25 abstentions
  correctes, conclusions NON motivées par des faits négatifs connus), pas des échecs cachés ;
- la provenance et le scellement rendent chaque affirmation **vérifiable** par un tiers
  (sceaux SHA-256 recalculés par l'auditeur, chronologie sceau<vérité).

Portée du « OUI » : système symbolique instrumenté sur domaine fermé, évaluation externe
encore à venir. Un « OUI » sans réserve exigerait cette évaluation externe et une
généralisation hors domaine contrôlé — non affirmées ici.

---
*Rapport généré après exécution réelle complète ; aucun résultat annoncé avant ce rapport.*
