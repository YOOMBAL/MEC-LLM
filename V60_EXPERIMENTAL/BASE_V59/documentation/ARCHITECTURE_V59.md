# MEC-LLM V59 — Architecture

## Modules (modules/, 15 fichiers, gelés)

| Module | Rôle |
|---|---|
| mec_noyau_v59 | types (11 statuts de connaissance), empreintes SHA-256, configuration/drapeaux d'ablation, garde-fous d'écriture |
| mec_memoire_persistante_v59 (M03) | persistance SQLite + export JSON + manifeste d'empreintes ; sauvegardes/restaurations contrôlées ; dédoublonnage FAIT/RELATION ; prédictions scellées ; journal |
| mec_acquisition_cognitive_v59 (M01) | analyse de corpus : enregistrements, implicites, manquants, ambiguïtés, contradictions déclarées |
| mec_identification_concepts_v59 (M02) | concepts IDENTIFIE/DECOUVERT, alias, canonicalisation |
| mec_structureur_v59 | alimentation mémoire : faits, propriétés, relations ; contrôle de provenance |
| mec_consolidation_v59 (M04) | fusions de doublons (gardien = statut le plus fort, noisy-or, traçabilité FUSION), récurrences → hypothèses A_VERIFIER (jamais promues automatiquement), principes réutilisables |
| mec_modelisation_v59 (M05) | modèles concurrents (MOD-A bioaccumulation, MOD-B exposition par milieu) avec variables, dépendances, contraintes, limites |
| mec_raisonnement_v59 (M06) | chaînage, déductions quantitatives dose/seuil avec unités cohérentes, conclusion négative démontrée (dose ≤ seuil), blocages motivés, comparaison d'hypothèses, détection de portées disjointes |
| mec_apprentissage_experientiel_v59 (M07) | conception d'expériences, prédiction SCELLÉE avant révélation, comparaison après vérification du sceau, enseignement VALIDE/A_VERIFIER |
| mec_revision_v59 (M08) | révision conservant l'historique complet, conditionnalisation, résolution de conflits VALIDE/REFUTE avec le perdant conservé actif |
| mec_transfert_v59 (M09) | structure abstraite (rôles), correspondances, rejet des ressemblances superficielles, refus structurés TRANSFERT_INCOMPATIBLE, résolution de problèmes inédits |
| mec_planification_v59 (M10) | plan 6 étapes (+1 si adaptation), vérifications, adaptations horodatées |
| mec_dialogue_explication_v59 (M11) | questions/réponses, explications avec chemin, citations id+source+statut, abstentions motivées, incertitudes déclarées |
| mec_auditeur_independant_v59 (M12) | audit SQLite en lecture seule (`mode=ro`) : provenance, identifiants, historique monotone, réfutations tracées, sceaux recalculés, journal, chronologie sceaux<vérités par dépendance, gel, BASE_V58, historique protégé |
| mec_garde_v59 | gel du code (modules, sessions, scripts, tests, tests_aveugles), baseline historique V24→V58 (6 621 fichiers), interdiction d'écriture hors V59 |

## Sessions (sessions/, processus Python réellement distincts)

1. `session1_apprendre.py` (S1) — corpus OBS-001..027 → 36 connaissances.
2. `session2_souvenir.py` (S2) — restauration exclusivement depuis le disque + 10 questions.
3. `session3_evoluer.py` (S3) — expériences à prédiction scellée, révisions, contradictions → 43 connaissances.
4. `session4_transferer.py` (S4) — problème Mirova inédit, transfert, prédiction scellée avant révélation des vérités.

Orchestrateur : `scripts/mec_orchestrateur_sessions_v59.py` (phases `toutes`/`s123`/`s4`,
réinitialisation contrôlée, gel, génération du problème sans vérité, révélation après
contrôle du sceau, comparaison, bilan des PIDs).

## Protocoles d'évaluation

- `tests/mec_tests_v59.py` — 12 familles A–L × 15 = 180 tests internes, attendus rédigés indépendamment.
- `tests_aveugles/` — générateur de cas (modèle indépendant du moteur), runner, scellement SHA-256, vérités écrites après contrôle du sceau, comparateur.
- `scripts/mec_ablations_v59.py` — 7 ablations × 50 cas, conditions comparables.
- `scripts/mec_non_regression_v59.py` — 34 versions × 3 cycles exécutées sur des copies (historiques intouchables).

## Organisation des données

- `memoire_persistante/` — DB principale (43 connaissances), exports, manifestes, sauvegardes ; `tests_iso/` = mémoires de test volatiles (hors gel).
- `predictions_scellees/` — 31 sceaux (S3, S4/transfert, 5 groupes aveugles, sceaux d'expériences).
- `verites_reference/` — vérités écrites uniquement après contrôle des sceaux (cachées pour un évaluateur externe futur).
- `sauvegardes/` — apres_S1, apres_S3, apres_S4.
- `manifestes/` — GEL_CODE_V59.txt, BASELINE_HISTORIQUE_V59.json, EMPREINTES_FINALES_V59.txt, MANIFESTE_FINAL_V59.json.
- `rapports/` — tous les résultats JSON + rapport final.
- `audits/` — verdict et rapport d'audit M12.
- `ablations/`, `non_regression/` — résultats d'ablations et copies d'exécution archivées.
