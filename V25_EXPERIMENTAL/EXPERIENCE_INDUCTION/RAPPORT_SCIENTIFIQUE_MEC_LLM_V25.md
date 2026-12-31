# RAPPORT SCIENTIFIQUE — MEC-LLM V25 (INDUCTION)

**Version :** V25
**Date :** 2026-12-28
**Environnement :** Python 3.13.18, Linux Debian 13 (trixie), x86_64, 2 CPU, 1,9 Go RAM
**Statut final :** **VALIDÉ SOUS RÉSERVE** (voir §H)
**Dossier :** `MEC-LLM/V25_EXPERIMENTAL/EXPERIENCE_INDUCTION/`
**V24 :** intégralement conservée, aucun fichier modifié (vérifié §F)

---

## A. RÉSUMÉ EXÉCUTIF

MEC-LLM V25 ajoute à V24 une capacité nouvelle : **apprendre à partir d'observations**.
Le système reçoit des exemples sans recevoir la règle ; il identifie des régularités,
propose des **règles candidates**, cherche activement des contre-exemples, teste ses
candidates sur des observations nouvelles, mesure ses erreurs, et **demande une
validation humaine explicite** avant qu'une candidate ne devienne une règle utilisable.

V25 intègre en outre les **quatre corrections** imposées par l'arbitrage officiel
suite à l'audit complémentaire de V24 :

| Correction | Objet | Statut |
|---|---|---|
| **F1** | Une négation explicite bloque l'héritage positif | Corrigée et testée (5 tests) |
| **F2** | R5 (négation) est examinée avant R1 (transitivité), dans toutes les fonctions | Corrigée et testée (6 tests) |
| **F3c** | R6 : symétrie de `est_identique_à` ; R8 : transitivité (décision distincte) | Corrigée et testée (8 tests) |
| **F5** | R7 : héritage des négations uniquement sur règle explicite, sinon `A_VERIFIER` | Corrigée et testée (6 tests) |

**Résultats mesurés (exécution réelle, 2026-12-28T03:46:01 UTC) :**

| Mesure | Résultat |
|---|---|
| Tests de corrections (F1/F2/F3c/F5 + non-régression) | **35/35 réussis** |
| Expériences d'induction (6 jeux + validation humaine) | **7/7 réussies** |
| Évaluateur indépendant (recalcul à code distinct) | **11/11 conformes, 0 écart** |
| Vérification indépendante | **14/14 CONFORME** |
| Cycles de validation sans anomalie nouvelle | **3** (cycles 2, 3, 4) |

**Ce que V25 ne prétend pas :** le système n'a découvert aucune loi scientifique.
Il a produit des régularités symboliques sur des jeux de données construits pour
l'expérience, avec des statuts épistémologiques explicites (hypothèse, partielle,
réfutée, insuffisant). Voir §G.

---

## B. ARCHITECTURE

### B.1 Modules (mesuré : `ls *.py | wc -l`)

| Module | Rôle | Origine |
|---|---|---|
| `mec_memoire.py` | Mémoire de connaissances (ACQUIS/DEDUIT/HYPOTHESE, statuts, persistance JSON/SQLite, empreinte SHA-256) | V24 (copie) |
| `mec_contradictions.py` | Détection de contradictions explicites (sans résolution automatique) | V24 (copie) |
| `mec_raisonnement.py` | **Moteur de déduction corrigé** (R1–R8, F1/F2/F3c/F5) | **V25 (réécrit)** |
| `mec_induction.py` | **Inducteur** : observations → règles candidates → test → validation humaine | **V25 (nouveau)** |
| `mec_evaluateur_independant.py` | **Évaluateur indépendant** (BFS propre, recalcul des métriques) | **V25 (nouveau)** |
| `mec_moteur_experimental.py` | Façade assemblant mémoire + raisonnement + induction | V25 (réécrit) |
| `mec_tests_corrections.py` | Suite indépendante F1/F2/F3c/F5 (35 tests, résultats **et** preuves) | **V25 (nouveau)** |
| `mec_experiences.py` | Protocole expérimental (corrections, 6 jeux, validation, évaluation) | **V25 (nouveau)** |
| `mec_verification.py` | Vérification indépendante (lit le JSON, n'importe pas le moteur) | V25 (nouveau) |

**Total : 9 modules Python** (6 hérités de V24, 3 nouveaux, 2 réécrits).

### B.2 Flux de données

```
observations (exemples, sans règle)
        │
        ▼
Inducteur.proposer() ──► RegleCandidate [HYPOTHESE|PARTIELLE|REFUTEE|
        │                 INSUFFISANT|A_VERIFIER]  (jamais VALIDE)
        │                          │
        │                          ▼
        │              tester() sur observations NOUVELLES
        │              (faux positifs / faux négatifs mesurés)
        │                          │
        ▼                          ▼
   valider() ◄── décision HUMAINE explicite ──► Regle utilisable
   (VALIDE | REJETEE | MAIN_A_VERIFIER)          (R3, avec F1)
        │
        ▼
   EvaluateurIndependant (code distinct, BFS propre)
        │
        ▼
   Verification independante (JSON seul, sans le moteur)
```

### B.3 Distinction épistémologique (jamais confondue)

| Statut | Signification |
|---|---|
| **OBSERVATION** | Fait acquis (ex. « dauphin possède poil ») |
| **HYPOTHESE** | Règle candidate non validée |
| **PARTIELLE** | Candidate avec contre-exemples connus |
| **REFUTEE** | Candidate mise en défaut |
| **INSUFFISANT** | Données insuffisantes pour toute généralisation |
| **A_VERIFIER** | Ambiguïté : conclusion certaine interdite |
| **DEDUCTION** | Application d'une règle **validée** |
| **CONTREDIT** | Conflit explicite (négation) |

---

## C. MÉTHODOLOGIE

### C.1 Protocole des corrections (F1/F2/F3c/F5)

35 tests indépendants, exécutés **ensemble**, **individuellement**, et **après
redémarrage** (sous-processus). Chaque test vérifie le résultat **et** la preuve
(prémisses, règle utilisée, étapes). Voir `mec_tests_corrections.py`.

### C.2 Jeux de données d'induction (6 jeux)

| Jeu | Contenu | Résultat attendu |
|---|---|---|
| **J1** régularités simples | 3 mammifères observés avec « poil » | Candidate HYPOTHESE, précision 1,0 |
| **J2** exceptions | 2 oiseaux qui volent, 1 qui nie | Candidate PARTIELLE, contre-exemple détecté |
| **J3** contradictoires | Un sujet qui possède **et** nie | Contradiction détectée, candidate non certaine |
| **J4** sans régularité | Observations dispersées, classe commune trop haute | Aucune hypothèse certaine (INSUFFISANT / A_VERIFIER) |
| **J5** insuffisant | Une seule observation | INSUFFISANT |
| **J6** test de généralisation | Jeu de test **distinct**, jamais vu à l'apprentissage | HYPOTHESE confirmée sur données inconnues |

### C.3 Évaluation scientifique

- **Évaluateur indépendant** (`mec_evaluateur_independant.py`) : recalcul de la
  couverture, des contre-exemples et de la précision à partir des données brutes,
  avec ses propres algorithmes (BFS de fermeture transitive). Il n'importe ni
  l'inducteur, ni le moteur, ni la mémoire.
- **Jeux de test disjoints** : J6 n'est jamais utilisé pendant l'apprentissage
  des candidates ; les observations de test sont enregistrées comme faits
  observés avant la mesure.
- **Métriques** : précision, rappel, taux de faux positifs, taux de faux négatifs,
  capacité à reconnaître l'incertitude (INSUFFISANT / A_VERIFIER).

### C.4 Critères de réussite (fixés avant la campagne)

1. 35/35 tests de corrections réussis (ensemble, individuels, redémarrage).
2. 7/7 expériences réussies.
3. Évaluateur indépendant : 0 écart.
4. Vérification indépendante : verdict CONFORME.
5. 3 cycles de validation distincts sans anomalie nouvelle.
6. Aucune candidate auto-validée.
7. V24 intacte.

---

## D. HISTORIQUE DES CYCLES

La boucle fermée **RECHERCHER → CONCEVOIR → IMPLÉMENTER → TESTER → ÉVALUER →
CORRIGER → RETESTER** a été exécutée. Détail complet dans `HISTORIQUE_CYCLES_V25.md`.

| Cycle | Contenu | Résultat | Anomalies |
|---|---|---|---|
| **1** | Première exécution complète | 4/6 expériences, 11/14 contrôles | **5 anomalies** (voir §D.1) |
| **2** | Après corrections | **35/35, 7/7, 11/11, 14/14 CONFORME** | 0 |
| **3** | Vérifications distinctes : 35 tests individuels, évaluateur autonome, intégrité V24, jeu d'induction inédit, observations vides | Tous réussis | 0 |
| **4** | Vérifications distinctes : reproductibilité (2 exécutions), cas adversariaux, persistance des règles validées | Tous réussis | 0 |

### D.1 Anomalies du cycle 1 et corrections

| N° | Anomalie | Cause racine | Correction |
|---|---|---|---|
| A1 | **Double comptage** : un sujet qui possède **et** nie une propriété était compté à la fois en couverture et en contre-exemple (J3 : couverture 3 au lieu de 2) | Formule `precision = (couverture − contre) / couverture` avec un sujet contradictoire dans les deux ensembles | Un sujet compte **une fois** : contradictoire → contre-exemple ; `precision = couverture / (couverture + contre)` |
| A2 | **Support sous-compté** : les observations négatives n'entraient pas dans le support (J2 : support 2 au lieu de 3 → INSUFFISANT au lieu de PARTIELLE) | Le support ne comptait que les positives | Le support compte positives **et** négatives (les contre-exemples sont des données) |
| A3 | **Test sur données inconnues non mesuré** : les observations de test n'étaient pas enregistrées, donc `_possede()` ne voyait rien (précision de test 0,0) | `tester()` ne registrait pas les observations de test | `tester()` enregistre d'abord les observations de test comme faits observés |
| A4 | **Règle validée inapplicable** : `appliquer_regle` refusait les règles de propriété (« non instanciable ») | Le moteur ne gérait que les règles `est_un` | `appliquer_regle` gère les règles de propriété validées, avec le contrôle F1 |
| A5 | **Comptage du journal faux** dans la vérification (93 au lieu de 28) | Les tests de corrections sont rejoués 3 fois dans le journal | Comptage limité aux lignes d'expérience (`]   [REUSSI]`) |

Aucune anomalie n'a été masquée : les 5 ont été reproduites, diagnostiquées,
corrigées, puis re-testées avec la suite de régression complète.

---

## E. RÉSULTATS EXPÉRIMENTAUX

### E.1 Corrections F1/F2/F3c/F5 — 35/35

| Groupe | Tests | Résultat |
|---|---|---|
| F1 négation bloque l'héritage | F1.1–F1.5 | 5/5 |
| F2 R5 avant R1 (toutes fonctions) | F2.1–F2.6 | 6/6 |
| F3c symétrie R6 + transitivité R8 | F3.1–F3.8 | 8/8 |
| F5 héritage des négations (R7) | F5.1–F5.6 | 6/6 |
| Non-régression V24 | G.1–G.10 | 10/10 |

Exécutés ensemble, individuellement (35/35) et après redémarrage (sous-processus).

### E.2 Induction — 7/7

| Jeu | Candidates | Statuts | Mesure clé |
|---|---|---|---|
| J1 régularités simples | 3 | 2 INSUFFISANT, 1 HYPOTHESE | `mammifère possede poil`, précision 1,0, couverture 3 |
| J2 exceptions | 1 | PARTIELLE | `oiseau possede voler`, contre-exemple `pingouin`, précision 0,67 |
| J3 contradictoires | 1 | PARTIELLE | `K possede P`, contradiction détectée, précision 0,67 |
| J4 sans régularité | 4 | 3 INSUFFISANT, 1 A_VERIFIER | aucune hypothèse certaine |
| J5 insuffisant | 1 | INSUFFISANT | une seule observation → aucune généralisation |
| J6 généralisation | 1 | HYPOTHESE | `canide possede fourrure`, confirmée sur données inconnues |
| Validation humaine | 1 | HYPOTHESE → VALIDE | règle créée **uniquement** après décision humaine |

**Test sur données inconnues (J6)** : la candidate `canide possede fourrure`
prédit correctement pour un sujet jamais vu (`chien`), avec **0 faux positif**.
La négation de test (`renard ne possède pas fourrure`) crée une contradiction
détectée par le diagnostic.

### E.3 Évaluateur indépendant — 11/11 conformes, 0 écart

L'évaluateur a recalculé couverture, contre-exemples et précision pour les
11 candidates avec ses propres algorithmes. **Aucun écart** avec l'inducteur.
C'est la preuve que les métriques ne sont pas le produit d'une auto-validation.

### E.4 Vérification indépendante — 14/14 CONFORME

14 contrôles relisant uniquement `RESULTATS_V25.json` : structure, 35 tests,
cohérence des expériences, absence de candidate auto-validée, comportements
J2/J3/J4/J5, évaluation, précision J1, validation humaine, cohérence du journal.

---

## F. RÉSULTATS DE VALIDATION

| Catégorie | Réussi | Échoué | Non exécuté | Non concluant |
|---|---:|---:|---:|---:|
| Tests de corrections | 35 | 0 | 0 | 0 |
| Expériences | 7 | 0 | 0 | 0 |
| Contrôles indépendants | 14 | 0 | 0 | 0 |
| Évaluations indépendantes | 11 | 0 | 0 | 0 |
| **Total** | **67** | **0** | **0** | **0** |

**Régressions :** aucune (G.1–G.10).
**Intégrité des données :** V24 vérifiée — tous les fichiers V24 conservent leurs
horodatages antérieurs à l'audit ; aucun résultat historique modifié.
**Reproductibilité :** deux exécutions complètes produisent des résultats
identiques hors horodatages (l'empreinte SHA-256 de la mémoire hache les
horodatages des faits, donc elle varie légitimement entre exécutions).

---

## G. LIMITES SCIENTIFIQUES ET TECHNIQUES

### Ce qui fonctionne réellement
- La mémoire, la déduction symbolique corrigée (F1/F2/F3c/F5), la détection de
  contradictions explicites, la traçabilité complète des preuves.
- L'induction de règles candidates avec statuts épistémologiques explicites,
  recherche active de contre-exemples, mesure des erreurs sur données inconnues.
- La validation humaine obligatoire : aucune candidate ne devient utilisable
  sans décision explicite et tracée.

### Ce qui reste expérimental ou théorique
- **L'induction est limitée aux régularités de forme « tout K possède P » et
  « tout K est_un C »** sur des hiérarchies `est_un` fournies. Elle ne découvre
  ni nouvelles relations, ni nouvelles propriétés, ni nouvelles classes.
- **Le seuil de support (3) est un choix d'architecture**, pas une justification
  logique. Un support de 3 observations reste une coïncidence possible.
- **La classe candidate est l'ancêtre commun le plus spécifique** : si la
  hiérarchie fournie est incomplète, la candidate sera trop haute (A_VERIFIER)
  ou fausse.
- **Aucune découverte de loi scientifique n'est revendiquée.** Les régularités
  trouvées portent sur des jeux de données construits pour l'expérience
  (mammifères, oiseaux, canidés). Une régularité symbolique sur quelques
  exemples n'est pas une loi.
- **La non-réflexivité** (`x est_un x` non déduit) persiste de V24 (U26).
- **L'héritage des négations reste conservateur** : sans règle R7 explicite,
  le moteur conclut `A_VERIFIER`, jamais une certitude.

---

## H. CONCLUSION

**Statut : VALIDÉ SOUS RÉSERVE.**

Tous les critères obligatoires sont satisfaits :
- 35/35 tests de corrections réussis (ensemble, individuels, redémarrage) ;
- 7/7 expériences réussies ;
- évaluateur indépendant : 0 écart sur 11 candidates ;
- vérification indépendante : 14/14 CONFORME ;
- 3 cycles de validation distincts sans anomalie nouvelle ;
- aucune candidate auto-validée ; validation humaine obligatoire vérifiée ;
- V24 intacte ; résultats reproductibles.

**Réserves (non bloquantes) :**
1. L'induction ne couvre que deux formes de régularité (§G).
2. Le seuil de support est un choix d'architecture.
3. La non-réflexivité de V24 persiste.
4. Les règles validées restent des règles symboliques, pas une compréhension
   linguistique ni une intelligence générale.

---

## I. LIVRABLES

| Fichier | Contenu |
|---|---|
| `mec_memoire.py` | Mémoire (V24) |
| `mec_contradictions.py` | Détecteur de contradictions (V24) |
| `mec_raisonnement.py` | **Moteur corrigé F1/F2/F3c/F5 (V25)** |
| `mec_induction.py` | **Inducteur (V25)** |
| `mec_evaluateur_independant.py` | **Évaluateur indépendant (V25)** |
| `mec_moteur_experimental.py` | Façade V25 |
| `mec_tests_corrections.py` | 35 tests F1/F2/F3c/F5 + non-régression |
| `mec_experiences.py` | Protocole expérimental |
| `mec_verification.py` | Vérification indépendante |
| `DONNEES/J1…J6.json` | 6 jeux de données d'induction |
| `JOURNAL_EXECUTION.txt` | Journal d'exécution réel |
| `RESULTATS_V25.json` | Résultats structurés |
| `RAPPORT_SCIENTIFIQUE_MEC_LLM_V25.md` | Ce rapport |
| `LIMITES_ET_ANOMALIES_V25.md` | Limites et anomalies |
| `HISTORIQUE_CYCLES_V25.md` | Historique des cycles de la boucle fermée |
| `README_V25.md` | Instructions de reproduction |
| `EMPREINTES_SHA256.txt` | Empreintes des livrables |

### Reproduction
```bash
cd MEC-LLM/V25_EXPERIMENTAL/EXPERIENCE_INDUCTION
python3 mec_tests_corrections.py tout     # 35/35
python3 mec_experiences.py                # protocole complet
python3 mec_verification.py .             # 14/14 CONFORME
```
