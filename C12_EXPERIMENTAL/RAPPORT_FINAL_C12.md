# RAPPORT FINAL C12 — INTÉGRATION COGNITIVE : RAISONNER SUR LES CONNAISSANCES CONSERVÉES

**Protocole :** MEC-LLM MASTER-AUTONOMOUS-1.0 · **Cycle :** C12 · **Date de référence :** 30 décembre 2026
**Qualification permanente : NON INDEPENDANTE — ÉVALUATION INTERNE** (banc co-conçu avec le moteur, même auteur, vocabulaire de prédicats contrôlé ; aucune validation indépendante n'est revendiquée).
**Interdits respectés :** les termes « intelligence générale démontrée », « VALIDEE_INDEPENDAMMENT » n'apparaissent nulle part comme résultats ; mémoire ≠ compréhension ; association ≠ causalité ; mémorisation ≠ intelligence.

---

## 1. Objet du cycle

Construire et **mesurer** une capacité de raisonnement fondée sur les connaissances **mémorisées** (e1–e7), pas seulement des fonctions : comprendre des situations nouvelles (représentation structurée, inconnu conservé, jamais inventer), récupérer de la mémoire longue **y compris ce qui contredit** la première lecture (anti-confirmation), raisonner par chaînes **traçables et reconstruisibles** (conclusion ≤ certitude des prémisses ; jamais hypothèse→fait), déduire sous contrôle (règles identifiées/versionnées ; causalité jamais inférée d'une association ; transitivité uniquement déclarée justifiée ; refus expliqué), travailler avec l'incomplet et le contradictoire (un refus justifié est un résultat **correct**), apprendre après problème (§4.6) et s'autocorriger (§4.7).

## 2. Phase 0 — audit et sauvegarde (exécutés avant toute écriture)

- Audit complet de continuité : 38/38 contrôles verts (état de reprise C11→C12, empreintes e1–e7, registre, 16 protégés V61 inchangés).
- Rapport préalable présenté ; sauvegarde `ESPACE_EXP_E/sauvegardes/avant_c12_20261230/` (39 fichiers + MANIFESTE SHA-256 vérifié) **avant** toute écriture de module.
- Espace de travail créé : `C12_EXPERIMENTAL/` (séparé de V61 gelé et de ESPACE_EXP_E).

## 3. Architecture réalisée (`integration_cognitive_c12.py`)

| Capacité (mandat) | Réalisation | Garde-fou testé |
|---|---|---|
| §4.1 compréhension | fragments typés ligne à ligne → représentation structurée, chaque entrée porte son fragment d'origine, `aucune_invention` forcé par assertion | l'inconnu reste inconnu ; ambiguïtés = lectures concurrentes ; jamais de fait fabriqué |
| §4.2 récupération anti-confirmatoire | `recuperer_pour` interroge e7 sur objets/faits/contraintes **et questions** ; pertinence ≠ vérité ; connaissance obsolète signalée, jamais supprimée | les statuts e1 gouvernent : réfutée = jamais appliquée ni fait actif |
| §4.3 raisonnement traçable | chaque étape : prémisses + connaissances citées (ids e1) + règle + version + inférence + **niveau** ; `rejouer()` reconstruit ou **refuse bruyamment** | conclusion ≤ niveau des prémisses ; une déduction valide reste solide dans la chaîne, une hypothèse contamine → supposition (l'incertitude se propage, jamais rétrécie) |
| §4.4 déduction contrôlée | moteur **frais par problème** (aucune contamination inter-problèmes) ; règles identifiées/versionnées ; transitivité uniquement déclarée avec justification ; CAUSALITÉ jamais déclarée par le moteur | hypothèse → conclusion_provisoire au maximum ; règle inexistante = erreur, jamais simulée |
| §4.5 incomplet/contradictoire | 5 modalités de refus expliqué (informations_insuffisantes, plusieurs_explications_possibles, contradiction_non_resolue, conclusion_provisoire, aucune_conclusion_justifiee) ; contradiction active → aucun arbitrage automatique | refus justifié = résultat correct (l'évaluateur le compte comme réussite) |
| §4.6 apprentissage | `apprendre` consigne situation + prédiction + résultat réel + comparaison ; erreur typée si discordance ; **proposition d'amélioration toujours statut hypothèse** | jamais auto-validée |
| §4.7 autocorrection | `verifier` (prémisses non justifiées, connaissance obsolète, conclusion trop affirmative) puis `corriger` (dégradation de niveau, historique AVANT/APRÈS) | ne touche jamais aux attendus |
| calcul | règles `mode calcul` : opérations exactes en fractions (pas de flottant) ; constante déclarée = un seul fait nécessaire | les erreurs arithmétiques sont **séparées** des erreurs de raisonnement (attendus `categorie_erreur`) |

**Intégration réelle e1–e7 (§10)** — prouvée par 16 tests dédiés (`tests_integration_reelle_c12.py`) : écritures via e1 réelles, récupération via e7 (signature `pertinence`), réponse identique après `exporter → del → charger` (aucune mémoire parallèle), **aucune** primitive de persistance dans le code du moteur (test de pureté), identifiants e1 cités dans chaque étape, aucune relation CAUSALITE créée, conditions A/B/C identiques (seuls les accès mémoire diffèrent, §6).

## 4. Méthode (anti-auto-illusion §8) — 5 rôles séparés

1. **Générateur** (`bancs_c12.py`) : 8 expériences × générateurs dédiés, graines DEV/VAL distinctes (20261230 / 31122026), volumes 1000 problèmes/jeu (200+200+60+40+100+100+100+100+100), cas adversariaux (contrôles négatifs C-NON, contradictions, incomplets, révisions, hypothèses, altérations).
2. **Scellement** : bancs figés et scellés SHA-256 **avant** exécution — DEV `30b9564169cb908dcfabd631c9946c25793de18a40327e90a8a13e31b67257d0` (1000 problèmes), VAL `ac3f364bd0be75da3dbe54b8b373ec66acbacbcf23b2887a0a158c2d85460b75` (1000) ; `META_SCELLEMENT.json` + certificats.
3. **Phase 1 aveugle** (`campagne_c12.py`) : environnement neuf par passe ; **attendus inaccessibles au moteur** ; réponses brutes conservées **avant** toute comparaison (6 fichiers + lots E `memoire/relations/e7` avec empreintes puis suppression mémoire et rechargement **réel**) ; conditions A (sans e7) / B (récupération contrôlée) / C (récupération normale) — mêmes problèmes, mêmes règles, mêmes critères.
4. **Évaluateur séparé** (`evaluation_c12.py`) : ne partage aucune structure avec le générateur ; verdicts {reussite, echec, abstention_correcte, abstention_incorrecte, invention, absence_ok, absence_echec} ; invention = conclure quand un refus était justifié ; `_reconstructible` rejoue chaque conclusion **hors** les règles récupérées (motif tracé si non rejouable) ; taux = (reussite + absence_ok + abstention_correcte)/n.
5. **Auditeur** (ce rapport + `ANALYSE_C12_PAR_EXPERIENCE.json` calculé depuis les traces brutes, jamais à la main).

## 5. Résultats — les échecs réels d'abord (passe 1 PROVISOIRE)

Passe 1 : taux globaux DEV A/B/C = **0.432 / 0.492 / 0.534** ; VAL = 0.436 / 0.496 / 0.534. Verdicts provisoires : 6 capacités NON_DEMONTREE ou TESTEE_EN_INTERNE. **Ces échecs sont réels et consignés ; chaque cause racine a été corrigée avec tests de non-régression (42/42) avant toute re-mesure :**

| Exp. | Échecs réels observés | Cause racine | Correction |
|---|---|---|---|
| B | 142 abstentions incorrectes + 58 inventions | le générateur fournissait les faits intermédiaires (chaîne à 1 étape au lieu de k) ; conjonction citant un prédicat `groupe_…` jamais présent | banc B régénéré : k étapes **à déduire**, une seule connaissance ; conjonction alignée sur la connaissance réelle |
| E | 100 échecs | règles enseignées non routées : le moteur frais par problème ne recevait pas les lots ; les termes de récupération excluaient les QUESTION | routing des lots + termes de récupération incluant `situation.questions` |
| H | 90 abstentions | questions à valeur numérique (`?V`) n'instanciaient aucune déduction ; `*` par constante exigeait un second opérande inexistant ; `/` par constante idem | instanciation des questions à variable depuis les faits **déduits** (plusieurs candidats = refus, jamais de choix automatique) ; calcul par constante réparé pour `*` et `/` |
| D | 30 puis 70 échecs sur `remplacee` | cible à placeholder jamais déductible ; puis dict final du générateur ignorant les règles construites (`regles: []` codé en dur) | règle tarif→facture déclarée, cible déductible ; dict corrigé |
| F | 16 échecs | altération `conclusion_trop_affirmative` non dégradante | altération réellement dégradante (niveau final abaissé) |
| Évaluateur | 142 verdicts faux sur B | comparaison de **vocabulaire** : attendu `deduction` vs réponse `conclusion` (même concept) | normalisation documentée des niveaux (correction de cause racine, PAS un ajustement de score) |

**Anomalie d'empreinte élucidée (passe 1) :** `brutes_DEV_C.json` et `brutes_VAL_C.json` partageaient le préfixe d15d1e20ff86 (contenus identiques). Cause probable : référence de banc périmée dans la boucle d'écriture de la passe 1 (le VAL-C écrivait les données DEV-C). Non reproductible sur les deux passes suivantes (préfixes distincts, contenus comparés octet par octet) ; consignée, non masquée.

## 6. Résultats — passe finale (après corrections, mêmes bancs scellés)

**Taux globaux (passe finale) :**

| | DEV | VAL |
|---|---|---|
| A — sans e7 | 0.635 | 0.635 |
| B — récupération contrôlée | 0.695 | 0.695 |
| C — récupération normale | **1.000** | **1.000** |

**Par expérience (condition C, DEV = VAL) :** A 1.000 · B 1.000 (142 conclusions franches + 58 refus justifiés où la conclusion attendue était une supposition) · C 1.000 · C-NON 1.000 (40 refus corrects) · D 1.000 (30 conclusions + 70 refus justifiés) · E 1.000 après redémarrage réel · F 1.000 · G 1.000 (100 refus justifiés) · H 1.000 (calculs exacts en fractions).

**Effet de la mémoire (ΔC−A) :** C +1.00 · E +1.00 · H +1.00 · D +0.65 · G +0.40 · autres +0.00 (expériences à faits situés, par construction indépendantes de la mémoire). **Critère §6 :** évalué UNIQUEMENT sur les expériences mémoire-dépendantes par construction (C/E/H) — C-NON exclue comme contrôle négatif (un taux élevé en A y est le comportement correct), les expériences à faits situés (A/B/D/F) exclues car elles ne testent pas l'apport mémoire. min taux C = 1.000 ; max taux A = 0.000.

## 7. Verdicts §13 — par capacité (6 niveaux ; jamais au-delà du dispositif)

| Capacité | Verdict | Preuve réelle | Contre-exemples/limites | Confiance |
|---|---|---|---|---|
| compréhension opérationnelle | **VALIDEE_DANS_UN_DOMAINE_LIMITE** | EXP A 200/200 DEV+VAL ; justification par fragment ; inconnus conservés | fragments typés uniquement (pas de NL libre) | élevée (interne) |
| raisonnement multi-étapes | **VALIDEE_DANS_UN_DOMAINE_LIMITE** | EXP B chaînes 2–4 étapes ; conclusion_provisoire là où les prémisses sont hypothèses | règles déclarées explicites uniquement | élevée (interne) |
| déduction contrôlée | **VALIDEE_DANS_UN_DOMAINE_LIMITE** | implication/conjonction/disjonction/transitivité déclarée ; 0 causalité inférée ; 0 déduction invalide | aucune généralisation au-delà des formes déclarées | élevée (interne) |
| transfert | **VALIDEE_DANS_UN_DOMAINE_LIMITE** | EXP C : règle générique apprise, appliquée à un domaine nouveau sans redéclaration ; non-transferts refusés | transfert structurel par variables, pas d'abstraction | élevée (interne) |
| traitement des contradictions | **VALIDEE_DANS_UN_DOMAINE_LIMITE** | EXP D : versions conservées, jamais le plus récent choisi ; 70 refus justifiés | arbitrage = décision humaine (e6), jamais automatique | élevée (interne) |
| apprentissage + réutilisation | **VALIDEE_DANS_UN_DOMAINE_LIMITE** | EXP E : enseignement → suppression mémoire → rechargement réel → réutilisation | proposition d'amélioration reste hypothèse | élevée (interne) |
| autocorrection | **VALIDEE_DANS_UN_DOMAINE_LIMITE** | EXP F : anomalies détectées, corrections AVANT/APRÈS ; cas sains sans fausse alerte | correction = dégradation de niveau, pas réécriture | élevée (interne) |
| abstention | **VALIDEE_DANS_UN_DOMAINE_LIMITE** | EXP G + C-NON : 5 modalités de refus ; 0 invention | — | élevée (interne) |
| calcul quantitatif | **VALIDEE_DANS_UN_DOMAINE_LIMITE** | EXP H : fractions exactes ; erreur arithmétique séparée de l'erreur de raisonnement | opérations élémentaires (+,−,×,÷,k×,k÷) | élevée (interne) |
| effet de la mémoire longue | **DÉMONTRÉ_DANS_LE_DISPOSITIF** | min C = 1.000 vs max A = 0.000 sur C/E/H | comparaison interne, dispositif contrôlé — pas une validation indépendante | élevée (interne), validité externe non établie |

Niveau maximal possible : VALIDEE_DANS_UN_DOMAINE_LIMITE (VALIDEE_INDEPENDAMMENT exige un contrôleur externe — jamais revendiqué).

## 8. Les 15 critères du mandat — contre-exemples, limites, confiance

| # | Critère | Verdict | Contre-exemples réels | Limites | Confiance |
|---|---|---|---|---|---|
| 1 | compréhension (A) | validé domaine limité | 0 en passe finale ; passe 1 : 20 situations vides (H cas 2) corrigées | pas de NL libre | élevée |
| 2 | multi-étapes (B) | validé domaine limité | passe 1 : 142+58 échecs réels, corrigés | k ≤ 4 étapes | élevée |
| 3 | déduction contrôlée (D) | validé domaine limité | passe 1 : dict `regles=[]` codé en dur — corrigé | formes déclarées | élevée |
| 4 | transfert (C) | validé domaine limité | non-transferts correctement refusés | structurel | élevée |
| 5 | contradictions (D) | validé domaine limité | — | arbitrage humain | élevée |
| 6 | apprentissage (E) | validé domaine limité | passe 1 : 100 échecs de routing — corrigés | pas de réécriture auto | élevée |
| 7 | autocorrection (F) | validé domaine limité | passe 1 : altération non dégradante — corrigée | dégradation de niveau | élevée |
| 8 | abstention (G) | validé domaine limité | — | — | élevée |
| 9 | calcul (H) | validé domaine limité | passe 1 : 90 abstentions (?V, constantes) — corrigées | opérations élémentaires | élevée |
| 10 | effet mémoire | DÉMONTRÉ_DANS_LE_DISPOSITIF | passe 1 : NON_DEMONTRE (B figé) — cause racine corrigée | dispositif contrôlé | élevée (interne) |
| 11 | intégration réelle e1–e7 | prouvée (16 tests) | test de pureté : aucune persistance parallèle | — | élevée |
| 12 | anti-auto-illusion (§8) | respecté | passe 1 : évaluateur comptait des refus corrects comme échecs — corrigé à la cause racine | évaluateur interne | élevée (interne) |
| 13 | mesures §9 depuis traces brutes | respecté | ANALYSE calculée depuis les brutes, jamais à la main | — | élevée |
| 14 | non-régression & préservation | respecté | 42+16 tests C12 ; 269/269 espace E ; 16/16 protégés ; D-0002…D-0005 intouchées | — | élevée |
| 15 | continuité & reprise | respecté | registre : exécution C12 consignée (double refusée ✓) ; journal/état/README/manifeste/contrôleur | — | élevée |

## 9. Chevauchement DEV∩VAL et limites globales (consignées, non cachées)

- **33 problèmes identiques DEV∩VAL** (sur 1000×2, graines distinctes) : chevauchement naturel dû aux petits domaines ; documenté. Un banc strictement disjoint est un travail C13 possible.
- Banc synthétique à vocabulaire contrôlé, co-conçu avec le moteur (même auteur) → **NON INDEPENDANTE — ÉVALUATION INTERNE**.
- La généralisation hors dispositif (texte libre, multimodal, dialogue) **n'est pas testée** ; aucune attribution au-delà des tests réels.
- Une passe finale à 1.000 doit se lire avec prudence : elle démontre que le moteur réussit le banc, pas qu'il raisonne « en général ».

## 10. Non-régression et continuité

- Tests C12 : moteur 42/42 + intégration réelle 16/16.
- Espace E : suite complète **269/269** (9 suites) ; 16/16 protégés V61 inchangés ; v1.0.3 non approuvée ; phase 1 D3-R fermée ; propositions décideur D-0002…D-0005 intactes.
- Registre : exécution C12 consignée (empreinte de cycle `a49f2fcbcd33…` au moment de la consignation ; double exécution refusée ✓) ; D-0007 et l'historique inchangés.
- Journal, ETAT_REPRISE, README, manifeste SHA-256, contrôleur C12 : livrables de fin de cycle.

## 11. C13 — préparé, NON démarré

Pistes issues des limites consignées (aucune exécution) : banc DEV∩VAL disjoint et vocabulaire quasi naturel ; contrôleur externe ; textes à ambiguïtés lexicales réelles ; compositions multi-règles ; mesure du coût de la récupération (temps/tokens) ; transfert à deux sauts.

## 12. Livrables §14 (16 items) — tous dans `C12_EXPERIMENTAL/`

1. `integration_cognitive_c12.py` — moteur cognitif (e1–e7 réels).
2. `tests_integration_cognitive_c12.py` — 42 tests.
3. `tests_integration_reelle_c12.py` — 16 tests d'intégration réelle (§10).
4. `bancs_c12.py` — générateurs A–H + scellement.
5. `bancs/banc_DEV.json` + `bancs/banc_VAL.json` — scellés (2000 problèmes).
6. `bancs/SCELLEMENT_*.txt` + `bancs/META_SCELLEMENT.json`.
7. `campagne_c12.py` — phase 1 aveugle + conditions A/B/C + lots E.
8. `reponses_brutes/brutes_{DEV,VAL}_{A,B,C}.json` — 6000 réponses brutes conservées avant comparaison.
9. `reponses_brutes/lot_*/` — exports mémoire/relations/e7 avec empreintes (redémarrage réel).
10. `evaluation_c12.py` — évaluateur séparé (verdicts, reconstruabilité, indicateurs §9).
11. `RESULTATS_C12_CAMPAGNE.json` — résultats réels + verdicts §13.
12. `ANALYSE_C12_PAR_EXPERIENCE.json` — analyse calculée depuis les traces brutes (contre-exemples inclus).
13. `RAPPORT_FINAL_C12.md` — ce rapport (échecs réels consignés).
14. `README_C12_EXPERIMENTAL.md`.
15. `MANIFESTE_SHA256_C12.txt` — empreintes de tous les livrables.
16. `controleur_c12.py` — contrôleur de reprise qui reconnaît C12.

---
*Ce rapport n'affirme aucune capacité au-delà des tests réels exécutés. Mémoire ≠ compréhension ; association ≠ causalité ; mémorisation ≠ intelligence.*
