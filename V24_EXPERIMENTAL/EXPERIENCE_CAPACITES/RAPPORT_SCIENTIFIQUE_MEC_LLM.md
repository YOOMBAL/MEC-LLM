# RAPPORT SCIENTIFIQUE — MEC-LLM

## Expérimentation de la mémoire, de l'apprentissage continu, du raisonnement, de la généralisation et de la détection des contradictions

**Espace expérimental :** `MEC-LLM/V24_EXPERIMENTAL/EXPERIENCE_CAPACITES/`
**Date d'exécution :** 2026-12-28 (UTC)
**Nature du système testé :** prototype de **raisonnement symbolique**.
Ce n'est **ni** un réseau neuronal, **ni** un LLM complet, **ni** une intelligence autonome.

---

## A. RÉSUMÉ EXÉCUTIF

### Objectif
Déterminer, par une expérimentation reproductible et exécutée réellement, si un petit moteur
symbolique peut démontrer six capacités : mémoire des connaissances, déduction, généralisation
de règle, apprentissage continu, détection de contradictions et traçabilité.

### Méthode
Construction d'un moteur symbolique minimal (5 modules, bibliothèque standard Python uniquement),
évaluation par 6 expériences protocolées, 26 tests unitaires, 10 tests de robustesse et une
**vérification indépendante** des résultats (script distinct recalculant les agrégats depuis le
fichier JSON, sans importer le code du moteur). **Trois exécutions complètes** ont été
réalisées (résultats et taux strictement identiques, voir §E.6).

### Résultats principaux (chiffres issus de `RESULTATS_EXPERIMENTAUX.json` et `JOURNAL_EXECUTION.txt`)

| Indicateur | Valeur |
|---|---|
| Expériences réussies | **6 / 6** |
| Tests d'expérience réussis | **71 / 71** |
| Tests unitaires réussis | **26 / 26** |
| Tests de robustesse réussis | **10 / 10** |
| Contrôles indépendants conformes | **28 / 28** |
| Taux de récupération mémoire (EXP1) | **100,00 %** (100/100, 0 perdu, 0 doublon) |
| Déductions correctes (EXP2) | **6 / 6** (0 incorrecte) |
| Contradictions détectées / construites (EXP5) | **3 / 3** (0 faux positif) |
| Connaissances perdues après apprentissage (EXP4) | **0** (202 conservées) |

### Conclusion générale
Dans le périmètre exact du protocole, le moteur **démontre effectivement** la conservation de
connaissances, la déduction symbolique justifiée, l'application d'une règle explicite à un
nouvel exemple, l'intégration de connaissances nouvelles sans perte, la détection de
contradictions sans résolution arbitraire et la traçabilité complète des conclusions.
Ces capacités sont de nature **symbolique et logique**, non statistique. Elles ne constituent
**pas** une preuve d'apprentissage automatique, de compréhension du langage naturel ou
d'intelligence générale.

---

## B. ENVIRONNEMENT

### Écart majeur avec le cahier des charges
Le cahier des charges annonçait **Windows / Python / VS Code / `C:\Mes-Sites-Web\MEC-LLM` / 16 Go RAM**.
L'audit préalable (Phase 1) a montré que **aucun de ces éléments n'est accessible** dans
l'environnement de travail réel, et que le dossier `C:\Mes-Sites-Web\MEC-LLM` **n'existe pas**.
Aucun fichier officiel n'a donc pu être protégé ni écrasé ; l'espace expérimental a été créé
entièrement neuf.

### Environnement réel d'exécution (mesuré au 2026-12-28)

| Élément | Valeur réelle |
|---|---|
| Système | Linux Debian 13 (trixie), noyau 6.1.190+ |
| Architecture | x86_64 |
| Interpréteur | `/usr/local/bin/python3` |
| Version Python | **3.13.18** |
| Processeurs | 2 cœurs |
| Mémoire vive | 1,9 Go (1,4 Go disponible) |
| Espace de travail | `/home/user/MEC-LLM/V24_EXPERIMENTAL/EXPERIENCE_CAPACITES/` |
| Dépendances | **aucune** (bibliothèque standard uniquement : `json`, `sqlite3`, `hashlib`, `tracemalloc`, `time`, `subprocess`, `tempfile`, `dataclasses`, `enum`, `unittest`-compatible maison) |

**Conséquence :** les résultats sont mesurés sur Linux/Python 3.13.18. Le code étant 100 % portable
et sans dépendance, la transposition sur Windows reste possible sans modification logique.
La **validité interne** des expériences n'est pas affectée par cet écart ; la **validité externe**
(temps de calcul) l'est, et les temps mesurés ne doivent pas être généralisés à la machine
Windows annoncée.

---

## C. ARCHITECTURE

### C.1 Modules

| Module | Rôle | Contenu principal |
|---|---|---|
| `mec_memoire.py` | Gestion des connaissances | `Connaissance` (id, sujet, relation, objet, origine, date, statut, type, confiance, justification, règle, prémices) ; `Memoire` (indexation, recherche, refus des doublons, persistance JSON/SQLite, empreinte SHA-256, vérification d'intégrité) |
| `mec_raisonnement.py` | Déduction et héritage | `MoteurRaisonnement` (R1–R5), `Preuve` (conclusion, prémices, règle, étapes, profondeur), `Regle` (règle générale explicite, distincte des faits) |
| `mec_contradictions.py` | Détection des incohérences | `DetecteurContradictions` (diagnostic en 3 types, propositions de résolution, `resoudre()` uniquement sur choix humain explicite) |
| `mec_moteur_experimental.py` | Façade | `MoteurExperimental` (assemblage), `JournalExecution`, `ResultatExperience`, `enregistrer_deduction()` |
| `mec_tests.py` | Tests | `CadreTest` + 26 tests unitaires (U01–U26) + 10 tests de robustesse (R01–R10) |
| `mec_experiences.py` | Protocole | 6 expériences mesurées (`perf_counter`, `tracemalloc`) |
| `mec_verification.py` | Contrôle indépendant | Recalcule les agrégats depuis le JSON, **sans importer le moteur** |

### C.2 Organisation de la mémoire
- **Vocabulaire contrôlé** : relations `est_un`, `possede_propriete`, `ne_possede_pas_propriete`,
  `est_identique_à`, `est_différent_de`.
- **Typage épistémologique strict** : `type ∈ {ACQUIS, DEDUIT, HYPOTHESE}` ;
  `statut ∈ {VALIDE, A_VERIFIER, CONTRADICTOIRE, REJETE}`.
- **Unicité** : tout triplet (sujet, relation, objet) est unique ; le doublon est refusé
  (`DoublonRefuse`). Un identifiant en doublon est **refusé**, jamais réassigné silencieusement.
- **Conservation** : aucune suppression ; un fait rejeté reste stocké avec le statut `REJETE`.
- **Persistance** : JSON (portable) + SQLite (vérification croisée), plus empreinte SHA-256
  de tout l'état.

### C.3 Fonctionnement du raisonnement
Cinq règles, toutes nommées et traçables :

| Règle | Contenu |
|---|---|
| `R1_TRANSITIVITE_EST_UN` | A `est_un` B, B `est_un` C ⇒ A `est_un` C |
| `R2_HERITAGE_PROPRIETE_DESCENDANT` | C `est_un` P, P `possede` X ⇒ C `possede` X (sens **descendant unique**) |
| `R3_INSTANCIATION_REGLE_EXPLICITE` | règle « tout K est_un C » + instance `est_un` K ⇒ instance `est_un` C |
| `R4_IDENTITE_PROPAGE_EST_UN` | A `est_identique_à` B, B `est_un` C ⇒ A `est_un` C |
| `R5_NEGATION_BLOQUE` | la présence d'un fait opposé interdit toute conclusion positive |

**Garanties anti-circularité :** seuls les faits `ACQUIS` servent de prémisses ; les faits
`DEDUIT` ne sont **jamais** réutilisés pour une nouvelle déduction. Les parcours sont bornés
par `max_profondeur` (50) et un ensemble de nœuds visités ; les cycles sont journalisés.

### C.4 Gestion des contradictions
Trois types détectés : `PROPRIETE_OPPOSEE`, `IDENTITE_OPPOSEE`, `CLASSE_NON_APPARTENANCE`.
Le moteur **diagnostique seulement** : les deux faits restent présents, aucun choix n'est
automatique, et quatre options sont proposées à un humain (`conserver_A_rejeter_B`,
`conserver_B_rejeter_A`, `marquer_a_verifier`, `aucune_action`). L'application n'a lieu
que sur appel explicite de `resoudre()`.

---

## D. RÉSULTATS DÉTAILLÉS

Source unique : `RESULTATS_EXPERIMENTAUX.json` (exécution définitive du **2026-12-28T03:08:17 UTC**)
et `JOURNAL_EXECUTION.txt`. **Trois exécutions complètes** (RUN1, RUN2, RUN3) présentent les
**mêmes résultats et les mêmes taux** ; seuls les temps de calcul varient (voir §E.6).
Le fichier `RESULTATS_EXPERIMENTAUX_RUN1.json` conserve la trace de la première exécution.

### D.1 Tableau de synthèse

| Expérience | Tests réalisés | Réussis | Échoués | Résultat |
|---|---:|---:|---:|---|
| Mémoire et conservation (EXP1) | 8 | 8 | 0 | **Réussi** |
| Raisonnement et déduction (EXP2) | 13 | 13 | 0 | **Réussi** |
| Généralisation (EXP3) | 13 | 13 | 0 | **Réussi** |
| Apprentissage continu (EXP4) | 7 | 7 | 0 | **Réussi** |
| Contradictions (EXP5) | 17 | 17 | 0 | **Réussi** |
| Récupération et traçabilité (EXP6) | 13 | 13 | 0 | **Réussi** |
| **Total expériences** | **71** | **71** | **0** | **6/6** |
| Tests unitaires (U01–U26) | 26 | 26 | 0 | **Réussi** |
| Tests de robustesse (R01–R10) | 10 | 10 | 0 | **Réussi** |
| Contrôles indépendants (`mec_verification.py`) | 28 | 28 | 0 | **Conforme** |

### D.2 Mesures détaillées par expérience

**EXP1 — Mémoire et conservation (100 connaissances)**

| Mesure | Valeur |
|---|---|
| Faits enregistrés | 100 |
| Faits retrouvés | 100 |
| Faits perdus | 0 |
| Doublons | 0 |
| Taux de récupération | 100,00 % |
| Identifiants uniques | oui |
| Concordance enregistré/récupéré | oui |
| Temps d'enregistrement | 0,006019 s |
| Temps de récupération | 0,000017 s |
| Pic mémoire (enregistrement) | 0,108 Mo |
| Intégrité mémoire | intacte |

**EXP2 — Raisonnement et déduction**

| Mesure | Valeur |
|---|---|
| Connaissances de départ / supplémentaires | 3 / 3 |
| Questions posées | 6 |
| Déductions attendues / correctes / incorrectes | 6 / 6 / 0 |
| Contrôles négatifs corrects | 3 / 3 |
| Exemple 1 | `canari est_un animal` → **DEDUIT** via R1, prémisses `FAIT_0001`, `FAIT_0002` |
| Exemple 2 | `canari possede_propriete vivant` → **DEDUIT** via R2, prémisses `FAIT_0001`, `FAIT_0002`, `FAIT_0003` |
| Temps par preuve | 0,000162 s / 0,000289 s |
| Relation inversée `oiseau est_un canari` | **INCONNU** (non inversée) |
| Propriétés non justifiées (`nager`, `parler`) | **INCONNU** (aucune invention) |

**EXP3 — Généralisation**

| Mesure | Valeur |
|---|---|
| Règles enregistrées | 2 (`REGLE_001` : tout mammifère est animal ; `REGLE_002` : tout poisson est animal) |
| `éléphant est_un animal` **avant** règle | INCONNU (via AUCUNE) |
| `éléphant est_un animal` **après** règle | **DEDUIT** via `R3_INSTANCIATION_REGLE_EXPLICITE` |
| Instances testées | éléphant, dauphin, chien, chat |
| Fait particulier inventé pour dauphin | **aucun** |
| Généralisation non abusive (`vit_dans_eau`) | INCONNU pour canari, dauphin, chien |
| Temps avant / après règle | 0,000101 s / 0,000126 s |

**EXP4 — Apprentissage continu**

| Mesure | Valeur |
|---|---|
| Connaissances initiales | 101 |
| Nouvelles connaissances | 100 |
| Total | 202 |
| Connaissances perdues | **0** |
| Anciennes accessibles / intactes | oui / oui |
| Nouvelles accessibles | oui |
| Conclusions rejouées / conservées | 2 / 2 |
| Temps d'intégration | 0,008309 s |
| Temps de récupération après apprentissage | 0,000041 s |
| Pic mémoire (intégration) | 0,105 Mo |
| Empreinte mémoire initiale / finale | `0441a802…` / `a5d1dc8c…` (différente, attendu) |

**EXP5 — Détection des contradictions**

| Mesure | Valeur |
|---|---|
| Contradictions construites / détectées | 3 / 3 |
| Types détectés | `PROPRIETE_OPPOSEE`, `IDENTITE_OPPOSEE`, `CLASSE_NON_APPARTENANCE` |
| Faux positifs (cas cohérent) | **0** |
| Temps de détection | 0,000225 s |
| Faits présents après détection | 6 (aucune suppression) |
| Choix arbitraire automatique | **aucun** |
| Résolution appliquée | `conserver_A_rejeter_B` — **choix explicite de l'opérateur** |
| Faits après résolution | `FAIT_0001` VALIDE, `FAIT_0002` REJETE (conservé) |

**EXP6 — Récupération et traçabilité**

| Mesure | Valeur |
|---|---|
| Conclusions testées | 2 |
| Rejeux | 10 |
| Reproductibilité | **oui** (statut, règle et prémisses identiques à chaque rejeu) |
| Déduction persistée | `FAIT_0004`, type **DEDUIT** (jamais ACQUIS) |
| Origines retrouvées | oui (`exp6_source`) |
| Règles appliquées identifiées | oui (R1, R2) |

### D.3 Tests de robustesse (10/10)

`R01` fait inexistant · `R02` concept inconnu · `R03` relation incorrecte · `R04` identifiant
en doublon · `R05` donnée mal formée · `R06` propriété contradictoire · `R07` relation circulaire ·
`R08` ajout répété · `R09` **redémarrage réel via sous-processus Python indépendant** ·
`R10` rechargement depuis le disque.

Dans chaque cas, `verifier_integrite()` reste vrai après l'erreur : **aucune corruption**.

---

## E. ANALYSE DES RÉSULTATS

### E.1 Mémoire et conservation — CE QUI FONCTIONNE
100/100 faits enregistrés et retrouvés, 0 perte, 0 doublon, 100 % de concordance, intégrité
préservée après erreur, après recharge JSON et SQLite, et après **redémarrage du programme dans
un sous-processus indépendant** avec empreinte identique.

**Limites :** volume testé modeste (100 puis 202 faits) ; pas de test de concurrence, pas de
panne simulée (coupure disque), pas de compression, pas de recherche plein texte.

### E.2 Raisonnement et déduction — CE QUI FONCTIONNE
Transitivité, héritage descendant et instanciation de règle produisent des conclusions **justifiées**
(prémisses + règle + étapes). Aucune propriété non justifiée n'est produite ; la relation
`est_un` n'est jamais inversée ; les faits `DEDUIT` ne servent pas de prémisses.

**Limites :** le raisonnement est déterministe et monotone ; il ne gère ni exceptions
(« les oiseaux volent **sauf** les pingouins »), ni quantificateurs, ni raisonnement temporel,
ni incertitude. La réflexivité n'est pas déduite (test U26 : `x est_un x` → INCONNU).

### E.3 Généralisation — CE QUI FONCTIONNE
L'application de `REGLE_001` à l'éléphant transforme une conclusion **INCONNU** en **DEDUIT**,
uniquement parce qu'une règle explicite a été fournie. La propriété `vit_dans_eau`, attachée au
seul poisson, n'est **jamais** propagée au canari, au dauphin ou au chien.

**Limites :** il s'agit de **généralisation logique par règle explicite**, et non de
généralisation statistique. Le moteur **n'apprend pas** la règle à partir des exemples : elle
est enregistrée par l'opérateur. Aucune induction n'est testée.

### E.4 Apprentissage continu — CE QUI FONCTIONNE
Les 101 connaissances initiales restent accessibles et intactes après l'ajout de 100 nouvelles ;
le total est exactement 202 ; 0 perte ; les 2 conclusions rejouées sont conservées.

**Limites :** unicité par triplet strict — impossible de représenter deux faits identiques
d'origines différentes (p. ex. une mesure répétée). Pas de fusion, pas de pondération,
pas de gestion du temps de validité.

### E.5 Contradictions — CE QUI FONCTIONNE
Les 3 contradictions construites sont détectées, avec identifiants des deux faits, type, date
et propositions de résolution. Aucune suppression silencieuse, aucun choix arbitraire, aucun
faux positif sur cas cohérent. La résolution n'est appliquée que sur choix explicite.

**Limites :** détection **explicite uniquement** — pas de détection de contradiction implicite
(par chaînage long, ou via l'héritage). La résolution est **simulée** dans l'expérience
(l'opérateur est le protocole lui-même) : il n'existe pas d'interface humaine réelle.

### E.6 Anomalies, erreurs découvertes et corrections effectuées

**Premier essai (avant corrections) — 4 anomalies, toutes documentées et corrigées :**

| N° | Anomalie observée | Diagnostic | Correction | Preuve de la correction |
|---|---|---|---|---|
| 1 | Test `U24` **échoué** : « perte de connaissances après erreurs » | **Défaut du test** : une opération volontairement légitime (nouveau triplet) était comptée comme une perte | Test réécrit (11 faits attendus, 4 erreurs attendues) | U24 = REUSSI |
| 2 | Test `R02` **non concluant** : `NameError: prouve` | **Faute de frappe** dans le test | Corrigée | R02 = REUSSI |
| 3 | Test `R04` **échoué** : identifiant en doublon accepté | **Choix de conception** : l'identifiant était réassigné silencieusement | Réassignation remplacée par un refus `DoublonRefuse` | R04 = REUSSI |
| 4 | EXP3 **échouée** : « règle poisson appliquée à poisson » | **Défaut du protocole** : l'instanciation exigeait `poisson est_un poisson`, non implémenté (réflexivité) | Instanciation sur un véritable exemplaire (`saumon est_un poisson`) ; limite de réflexivité documentée et testée en U26 | EXP3 = REUSSI |
| 5 | EXP4 **non concluante** : `DoublonRefuse` | **Défaut du protocole** : un fait déjà généré était ré-enregistré ; décompte « 201 » incorrect | Protocole corrigé (101 faits initiaux, total attendu 202) | EXP4 = REUSSI |
| 6 | **Traçabilité** : les étapes de raisonnement (`etapes`) n'apparaissaient pas dans les preuves | **Bug réel du moteur** : le champ `etapes` était calculé mais non transmis au constructeur `Preuve` (R1, R2, R3, R4, observation) | Correction des 6 sites | EXP2/EXP3 affichent des étapes complètes |

**Vérification indépendante (phase 6) — 3 anomalies de métrologie, corrigées :**

| N° | Anomalie | Diagnostic | Correction |
|---|---|---|---|
| 7 | `deductions_correctes` = 13 pour 6 déductions attendues (EXP2) | Le compteur incluait les tests négatifs | Compteurs distincts : déductions positives / contrôles négatifs |
| 8 | `deductions_conservees` = 1/2 (EXP4) | Une « déduction » rejouée était en fait un fait `ACQUIS` | Mesures renommées `conclusions_rejouees` / `conclusions_conservees` |
| 9 | Journal : 71 `[REUSSI]` vs JSON : 107 | Format de journal différent entre tests et expériences | Format unifié `[REUSSI]` |

Après ces 9 corrections, la vérification indépendante donne **28/28 contrôles conformes**.

**Reproductibilité (3 exécutions complètes, dont une via les seules commandes du README) :**

| Mesure (s) | RUN1 | RUN2 | RUN3 | Écart max |
|---|---:|---:|---:|---:|
| Enregistrement EXP1 | 0,006283 | 0,006570 | 0,006019 | 1,09 |
| Récupération EXP1 | 0,000027 | 0,000017 | 0,000017 | 1,59 |
| Intégration EXP4 | 0,008871 | 0,008457 | 0,008309 | 1,07 |
| Détection EXP5 | 0,000316 | 0,000202 | 0,000225 | 1,56 |

**Résultats et taux strictement identiques** entre les trois exécutions (6/6 expériences,
71/71 tests d'expérience, 26/26 tests unitaires, 10/10 robustesse, 28/28 contrôles).
Les temps varient jusqu'à **±59 %** sur des opérations de l'ordre de la milliseconde,
ce qui est attendu ; ils ne constituent **pas** des mesures de performance stables et ne
doivent pas être utilisés comme benchmarks.

**Limites qui subsistent :** voir `LIMITES_ET_ANOMALIES.md` (14 limites recensées).

---

## F. CONCLUSION SCIENTIFIQUE

Réponses aux sept questions posées par le protocole :

| N° | Question | Réponse | Niveau de preuve |
|---|---|---|---|
| 1 | Le système conserve-t-il ses connaissances ? | **Oui**, dans le protocole testé : 100/100 retrouvés, 0 perte, recharge et redémarrage sans perte, 0 perte après apprentissage | Fort (JSON + SQLite + sous-processus + 2 exécutions + contrôle indépendant) |
| 2 | Peut-il effectuer des déductions valides ? | **Oui** : transitivité, héritage, instanciation de règle, identité, avec justification complète | Fort sur les règles testées, **limité** au vocabulaire de 5 relations |
| 3 | Peut-il appliquer une règle à un nouvel exemple ? | **Oui** : éléphant → animal par `REGLE_001` | Fort, mais la règle est fournie, non apprise |
| 4 | Peut-il apprendre sans oublier ? | **Oui** sur le protocole : 202 connaissances, 0 perte | Moyen (volume limité, pas de stress) |
| 5 | Peut-il détecter des contradictions ? | **Oui** : 3/3, 0 faux positif, sans résolution arbitraire | Fort sur contradictions explicites ; **non testé** sur contradictions implicites |
| 6 | Peut-il justifier ses conclusions ? | **Oui** : prémisses + règle + étapes + origines + reproduction | Fort |
| 7 | Quelles capacités ne sont pas encore démontrées ? | Apprentissage de règles par induction, compréhension du français, raisonnement non monotone, gestion de l'incertitude, mise à l'échelle, apprentissage statistique/neural | — |

**Conclusion nuancée :** le prototype démontre des mécanismes symboliques réels, reproductibles
et traçables. Il ne démontre **ni** l'apprentissage automatique, **ni** la compréhension,
**ni** la généralisation statistique. Toute extrapolation au-delà de ces mécanismes serait
une surinterprétation.

---

## G. NIVEAU DE MATURITÉ

Échelle du protocole (0 non implémentée → 5 robustesse évaluée sur protocole étendu).
Aucun niveau n'est attribué sans preuve vérifiable.

| Capacité | Niveau | Justification factuelle |
|---|---|---|
| Mémoire et conservation | **4** | 100 faits, double persistance (JSON + SQLite), recharge, redémarrage sous-processus, erreur sans corruption, 2 exécutions reproductibles, vérification par script indépendant. **Pas 5** : protocole non étendu (pas de concurrence, pas de volume important, pas de panne). |
| Raisonnement et déduction | **3** | 5 règles validées sur 6 scénarios + 26 tests unitaires ; conclusions justifiées et reproductibles. **Pas 4** : pas d'évaluateur indépendant du code, pas de scénarios adverses. |
| Généralisation | **3** | Règle explicite appliquée à 5 instances, tests négatifs validés. **Pas 4** : une seule famille de règles, aucune induction. |
| Apprentissage continu | **3** | 202 connaissances, 0 perte, conclusions conservées. **Pas 4** : protocole en une seule séquence, pas de stress ni de volume important. |
| Détection des contradictions | **3** | 3 types, 0 faux positif, interdictions respectées. **Pas 4** : contradictions explicites seulement, résolution simulée. |
| Récupération et traçabilité | **3** | Prémisses, origines, règles, reproduction sur 10 rejeux. **Pas 4** : pas d'audit externe. |
| Apprentissage de nouvelles règles (induction) | **0** | Non implémentée |
| Compréhension du français | **0** | Non implémentée |
| Apprentissage statistique / neuronal | **0** | Non implémenté |
| Raisonnement non monotone (exceptions) | **0** | Non implémenté |
| Gestion de l'incertitude | **0** | Non implémentée |

---

## H. PROCHAINES ÉTAPES

### H.1 Corrections indispensables (avant toute extension)
1. **Interface humaine réelle** pour la résolution des contradictions (actuellement simulée).
2. **Représentation des origines multiples** : autoriser plusieurs sources pour un même triplet
   (aujourd'hui le doublon est refusé, ce qui empêche de représenter une mesure répétée).
3. **Détection de contradictions implicites** : croiser le détecteur avec le chaînage de déduction.
4. **Très petits volumes** : dire explicitement, dans l'interface, que les temps mesurés sont
   de l'ordre de la milliseconde et ne sont pas des benchmarks.

### H.2 Améliorations de la mémoire
5. Indexation par `objet` et `relation` (aujourd'hui balayage linéaire).
6. Persistance incrémentale + journal d'audit horodaté.
7. Cache de preuves pour les questions répétées.
8. Mise à l'échelle testée (1 000, 10 000 faits) avec mesure réelle.

### H.3 Améliorations du raisonnement
9. Chaînage arrière (but → prémisses) en plus du chaînage avant.
10. Héritage avec **exceptions** (raisonnement non monotone).
11. Règles à variables et quantificateurs, avec explicitation du domaine de validité.
12. Réflexivité explicite et configurable (aujourd'hui non déduite, test U26).

### H.4 Apprentissage de nouvelles règles
13. **Proposition** de règles candidates à partir d'exemples (induction), **soumisses à
    validation humaine** — jamais appliquées automatiquement.
14. Distinction formelle entre « règle proposée », « règle validée », « règle réfutée ».
15. Traçabilité de la preuve de chaque règle proposée.

### H.5 Compréhension du langage français
16. Analyse de phrases simples en triplets (sujet, relation, objet) avec **désambiguïsation
    obligatoire** et demande de clarification en cas d'ambiguïté.
17. Refus explicite de toute conversion non validée d'un énoncé naturel en fait certain.

### H.6 Apprentissage statistique et neuronal
18. Non réalisé ici. Le projet `ns01` visible sur le Drive (adaptateur LoRA, modèle GGUF,
    `chat.py`) relève d'une **autre** expérimentation et n'a **pas** été modifié.
19. Si un volet neuronal est ajouté, séparer strictement : le symbolique reste la couche de
    justification, le statistique reste une **hypothèque** (`HYPOTHESE`), jamais un `ACQUIS`.

### H.7 Expérimentation scientifique
20. Protocole **randomisé** (génération des 100 faits par graine fixe, reproductible).
21. Tests de significativité et intervalles de confiance sur les temps.
22. Comparaison à une **ligne de base** (p. ex. recherche linéaire naïve) pour prouver que
    l'indexation apporte un gain.
23. **Reproduction par un tiers** : le code étant stdlib et portable, une indépendance réelle
    reste à obtenir.
24. Publier un échec documenté si une expérience ne passe pas : les résultats négatifs sont
    déjà conservés (statut `REJETE`).

---

## ANNEXE — Fichiers produits

| Fichier | Rôle |
|---|---|
| `mec_memoire.py` | Mémoire des connaissances |
| `mec_raisonnement.py` | Déduction et héritage |
| `mec_contradictions.py` | Détection des incohérences |
| `mec_moteur_experimental.py` | Façade principale |
| `mec_tests.py` | Tests unitaires + robustesse |
| `mec_experiences.py` | Exécution des 6 expériences |
| `RESULTATS_EXPERIMENTAUX.json` | Résultats structurés (RUN2, définitif) |
| `JOURNAL_EXECUTION.txt` | Sorties réelles (RUN2, définitif) |
| `RAPPORT_SCIENTIFIQUE_MEC_LLM.md` | Ce rapport |
| `LIMITES_ET_ANOMALIES.md` | Limites et anomalies |
| `README.md` | Instructions de reproduction |

**Fichiers complémentaires** (ajoutés par la phase 6 et la reproductibilité, documentés dans
`LIMITES_ET_ANOMALIES.md`) :
`mec_verification.py` (vérification indépendante), `RESULTATS_EXPERIMENTAUX_RUN1.json`,
`JOURNAL_EXECUTION_RUN1.txt`, `JOURNAL_TESTS_UNITAIRE.txt`, `JOURNAL_RUN2_EXTRAIT.txt`.
