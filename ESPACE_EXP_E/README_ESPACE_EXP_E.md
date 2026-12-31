# ESPACE EXPÉRIMENTAL E — MEC-LLM

**Ouvert :** 2026-12-29 (MASTER-AUTONOMOUS-1.0) · **Indépendance :** AUCUNE dépendance à l'approbation D3-R ; AUCUN moteur (M11–M14), AUCUN banc, AUCUN historique modifié.

## Rôle
Espace versionné pour les évolutions autorisées hors D3-R : mémoire traçable, relations typées, questions/hypothèses, autoévaluation, boucle expérimentale intégrée, registre des décisions.

## État des composants (2026-12-30, fin C09-début)
| Composant | Fichier | Tests | Statut réel |
|---|---|---|---|
| e1 — mémoire de connaissances | `memoire_connaissances_e1.py` | 30/30 | Implémenté et testé |
| e2 — relations typées | `relations_typees_e2.py` | 58/58 | Implémenté et testé (association ≠ dépendance ≠ causalité appliquées par le schéma) |
| e3 — questions / hypothèses | `questions_hypotheses_e3.py` | 39/39 | Implémenté et testé (conclusion refusée si preuves insuffisantes ; jamais un fait) |
| e4 — autoévaluation | `autoevaluation_e4.py` | 25/25 | Implémenté et testé (interne ; « capacite_generale » refusé par construction) |
| e5 — boucle expérimentale intégrée | `boucle_experimentale_e5.py` | 36/36 + intégration 12/12 | Implémenté, testé, validé SUR DOMAINE SYNTHÉTIQUE LIMITÉ (8 scénarios DEV+VAL) |
| e6 — mémoire des décisions (v2) | `decisions_e6.py` | 28/28 | Finalisé (15 champs, 7 statuts à transitions, versioning, remplacement non destructif, liens+cycles, journal d'exécution des cycles) |
| contrôleur de reprise | `reprise_controlee_c10.py` | via continuité 18/18 | Diagnostic 10 étapes, corruption ≠ décalage, jamais de réparation automatique |

**Suite complète : 246/246** (8 suites, exécution réelle à chaque cycle) · État d'autoévaluation : `AUTOEVALUATION_ETAT.json` (9 prétentions « teste » + 1 « valide_domaine_limite » avec preuves réelles) · Registre des décisions : format v2, 6 décisions, exécution C10 consignée, 4 propositions décideur intouchées.

## e5 — ce qui est démontré (et ce qui ne l'est pas)
- Boucle réelle : observation (e1) → lacunes/questions (e3) → cycle ≥2 hypothèses concurrentes + prédictions (e3) → planification d'expériences AVANT tout résultat (garde anti-sélection) → conflits tracés (e2) → résultat = entrée « experience » (séparation des données) → comparaison mécanique → élimination par règles FIGÉES → conclusion provisoire JAMAIS un fait → retour en mémoire (e1 « decision » statut hypothese, e2 associations, e4 prévisions à verdict calculé).
- 8 scénarios exécutés réellement (5 DEV + 3 VAL indépendant) : 3 conclusions provisoires, 5 refus argumentés (vivantes / non discriminant / contradiction / préuves insuffisantes) ; hypothèse initialement privilégiée correctement invalidée ; rejouage conforme 8/8 ; paquets de reproductibilité dans `reproductibilite/`.
- **Non démontré** : compréhension, monde réel, généralisation — résultats d'expérience ENREGISTRÉS (déclarés), pas mesurés par instruments réels ; qualification « NON INDEPENDANTE — ÉVALUATION INTERNE ».

## Limites déclarées (ne pas sur-déclarer)
- Les composants MÉMORISENT et STRUCTURENT ; ils ne COMPRENNENT pas et ne vérifient pas la vérité dans le monde.
- Confiances = valeurs déclarées ; agrégations = heuristiques de tri, pas des mesures de vérité.
- e5 validé uniquement sur les scénarios synthétiques de `jeux_experimentaux/` ; aucune capacité générale démontrée.

## Sauvegardes
`sauvegardes/avant_e2_2026-12-30/`, `avant_e3_2026-12-30/`, `avant_e4_2026-12-30/`, `avant_e5_2026-12-30/`, `avant_e6_2026-12-30/` (manifestes SHA-256).

## Feuille de route
- **C10 TERMINÉ (2026-12-30)** — continuité décisionnelle : e6 v2 + contrôleur de reprise + campagnes §4/§5/§6 (10 cycles, interruptions, corruptions, restaurations) ; fidélité e6 démontrée.
- **C11 (suivant, préparé)** — e7 : mémoire longue inter-cycles (conservation à long terme des connaissances, relations, hypothèses, expériences, erreurs, décisions).
- **Prospectif (décision décideur)** : toute intégration aux moteurs gelés ou au lexique v1.0.x est INTERDITE sans décision ; v1.0.3 reste PRÊTE POUR DÉCISION, non approuvée.
- **Prospectif (décision décideur)** : toute intégration aux moteurs gelés ou au lexique v1.0.x est INTERDITE sans décision ; v1.0.3 reste PRÊTE POUR DÉCISION, non approuvée.

## Règles de l'espace
1. Toute évolution : audit → sauvegarde → développement → tests (normaux/limites/contradictoires) → non-régression réelle → empreintes → journal.
2. Interdits : moteurs gelés, bancs, attendus historiques, journal de règles historique, point d'arrêt D3-R, corriger les attendus pour réussir.
3. Causes profondes corrigées, jamais les symptômes ; anomalies consignées dans JOURNAL_EVOLUTION_MEC_LLM.md.
4. Qualification : évaluation interne — jamais présentée comme validation externe.


---

## ADDENDUM C11 (2026-12-31) — mémoire longue e7 terminée

- **e7 (`memoire_longue_e7.py`)** : MemoireLongue, couche au-dessus de e1–e6 — catégories A–F interconnectées (identités, sémantique, relations, épisodique, décisionnel, temporel), 5 types relationnels e7 déclarés dans e2, sessions de travail, récupération à raisons (pertinence ≠ vérité, « informations insuffisantes » explicite), état à une date par replay, périodes de validité, obsoletes SIGNALÉS sans suppression, contradictions coexistantes, doublons sémantiques rapport-seulement, index compact réversible.
- **Tests : 269/269 sur 9 suites** (e7 : 23/23) ; mesures e4 réelles M-0026…M-0034 ; P-0011/P-0012 teste, P-0013 valide_domaine_limite ; PR-0013 ≥269 → atteinte (verdict calculé).
- **Campagne §8 (DEV 20261231 / VAL 31122026)** : 1125 connaissances, 500 relations, 100 expériences, 100 décisions, 369 recherches, 5 sessions fermeture/reprise — récupération exacte, statuts invariants, 30 contradictions coexistantes, VAL jamais utilisé pour adapter le moteur (`RESULTATS_C11_CAMPAGNE.json`).
- **Registre** : D-0007 appliquée (liens D-0001), exécution C11 consignée (double refusée), 4 propositions décideur intactes.
- **C12 préparé, NON commencé** : intégration cognitive (connaissances conservées → problèmes nouveaux) ; stockage ≠ compréhension.
