# RAPPORT D'AUDIT COMPLÉMENTAIRE — V24 (EXPERIENCE_CAPACITES)

**Date :** 2026-12-28
**Auditeur :** agent (sandbox), script `mec_audit_v24.py`
**Périmètre :** vérification, sans modification des résultats historiques V24.
**Fichiers V24 intacts :** vérifié — aucun horodatage de fichier V24 postérieur à l'audit ;
tous les résultats de l'audit sont écrits dans `AUDIT_COMPLEMENTAIRE_V24/`.

**Méthode :** le script importe les modules V24 **en lecture seule** et ne lance aucune
expérience. Il recalcule, relit et, pour les règles R1–R5, compare le moteur à un
**oracle naïf écrit indépendamment** (BFS, code distinct).

---

## SYNTHESE — 6 résultats

| N° | Question | Résultat | Gravité |
|---|---|---|---|
| 1 | Écart EXP4 (101 + 100 ≠ 202) | **Anomalie de présentation** : 101 + 100 = 201, le total 202 inclut **1 déduction** non montrée dans le tableau | Faible (le total est correct, l'équation affichée est incomplète) |
| 2 | Nombre réel de modules | **7 modules** Python, le rapport annonce **5** | Faible (incohérence de chiffre) |
| 3 | Cohérence journaux / JSON / rapport | **0 écart** (les 2 écarts initiaux étaient des **artefacts de mon outil d'audit**) | Aucune |
| 4 | Les 28 contrôles sont-ils de la simple reproduction ? | **8/28 (29 %) recomptent** des totaux ; **20/28 vérifient des relations** (taux recalculé, équations, types, empreinte, positivité). L'audit ajoute un **oracle indépendant** | Moyen (la vérification n'est pas qu'une copie, mais une partie l'est) |
| 5 | Tests logiques indépendants R1–R5 | **R1 : 0 désaccord · R2 : 0 · R3 : 1 (réflexivité) · R4 : 0 · R5 : cohérent** sur 10 concepts / 15 arêtes, graine 12345 | Faible |
| 6 | Conclusions incorrectes passant les tests | **2 conclusions incorrectes réelles** (F1, F2) · **2 incompletudes** (F3c, F5) | **Élevée** |

---

## 1. ÉCART DE COMPTAGE EXP4

### Constat
`RESULTATS_EXPERIMENTAUX.json` déclare :
`connaissances_initiales = 101`, `nouvelles_connaissances = 100`, `total_connaissances = 202`.

Or **101 + 100 = 201**, pas 202. L'écart est de **+1**.

### Cause racine
Le protocole de l'expérience 4 enregistre, après les 101 faits initiaux, **une déduction**
(`concept_initial_000 possede_propriete vivant`, type `DEDUIT`). Le total 202 est donc :
`100 faits + 1 propriété + 1 déduction + 100 nouveaux = 202`.

### Verdict
**Le résultat est juste, la présentation est incomplète.** Le tableau du rapport §D.2 affiche
« initiales 101, nouvelles 100, total 202 » sans faire apparaître le terme `+ 1 déduction`.
C'est précisément l'écueil que la mission cherchait, et il est réel — mais il s'agit d'une
**imprécision de lecture**, pas d'une erreur arithmétique.

### Recommandation
Dans V25 et dans toute présentation : écrire explicitement
`total = 100 initiaux + 1 propriété + 1 déduction + 100 nouveaux = 202`.

---

## 2. NOMBRE RÉEL DE MODULES PYTHON

### Constat
```
mec_contradictions.py       (exigé)
mec_experiences.py          (exigé)
mec_memoire.py              (exigé)
mec_moteur_experimental.py  (exigé)
mec_raisonnement.py         (exigé)
mec_tests.py                (exigé)
mec_verification.py         (additionnel, phase 6)
```
**7 fichiers** au total : **6 exigés** + **1 additionnel** (`mec_verification.py`, annoncé
comme tel dans le rapport §H et dans `LIMITES_ET_ANOMALIES.md`).

Le résumé exécutif du rapport affirme « **5 modules** ».

### Verdict
**Incohérence de chiffre** dans le résumé exécutif. Le §C.1 du même rapport liste correctement
7 modules : les deux passages se contredisent.

### Recommandation
Ne jamais annoncer un nombre de modules sans le mesurer (`ls *.py | wc -l`).

---

## 3. COHÉRENCE JOURNAUX / JSON / RAPPORT

Huit contrôles croisés, **0 écart** :

| Contrôle | Résultat |
|---|---|
| C1 totaux réussis JSON (107) = marqueurs `[REUSSI]` du journal (107) | OK |
| C2 synthèse = 6/6 expériences | OK |
| C3 EXP1 100/100/0/0 présent dans le rapport | OK |
| C4 temps EXP1 présent dans le rapport et le JSON | OK |
| C5 date d'exécution présente dans le JSON | OK |
| C6 liste des 26 tests unitaires : journal = JSON | OK |
| C7 liste des 10 tests de robustesse : journal = JSON | OK |
| C8 nombre d'exécutions mentionné dans le rapport | OK |

### Transparence sur les deux « écarts » initiaux
Mon premier passage a signalé C6 (25 au lieu de 26) et C7 (9 au lieu de 10). Cause : **mon
propre outil d'audit** — une expression rationnelle qui ne tolérait ni les chiffres
(`U02_IDENTIFIANTS_UNIQUES_100`) ni les accents (`R09_REDÉMARRAGE_PROGRAMME`). Les deux
écarts étaient des **artefacts de l'auditeur**, pas des incohérences de V24. Corrigés.

---

## 4. NATURE RÉELLE DES 28 CONTRÔLES INDÉPENDANTS

### Constat
`mec_verification.py` **n'importe pas** le moteur : il relit le JSON et recalcule. C'est
donc bien un contrôle distinct du programme. Mais sa **nature** est diverse :

**8 contrôles (29 %) se limitent à recompter** des totaux déjà produits :
- `synthese: nombre d'experiences reussies`, `synthese: tests unitaires reussis`,
  `synthese: tests robustesse reussis`
- `coherence interne: realise = reussi + echoue + non concluant` (×2 : unité, robustesse)
- `bilans unitaires / bilans robustesse: realise = reussi + echoue + non concluant`
- `journal: nombre de [REUSSI] coherent avec le JSON`
- `environnement: Python declare`

**20 contrôles (71 %) vérifient des relations** non triviales :
taux de récupération recalculé, égalité `total = initiales + nouvelles + déductions`,
égalité `conclusions_conservees = conclusions_rejouees`, égalité
`contradictions_construites = detectees`, présence des 3 types de contradiction,
égalité `faux_positifs = 0`, égalité `faits_apres_detection = 6`, empreinte modifiée,
déductions correctes = attendues, prémisses non vides, temps strictement positifs,
structure du JSON.

### Verdict
La vérification **ne se limite pas** à reproduire les compteurs — 71 % de ses contrôles
portent sur des relations. Mais **29 % sont de la redite arithmétique**, ce qui est
exactement la critique que la mission soulevait.

### Ce que cet audit ajoute (véritablement indépendant)
La partie **E** ne recompte rien : elle construit un **oracle naïf** (BFS de fermeture
transitive, union de propriétés) avec un **code distinct**, puis compare le moteur à cet
oracle sur un graphe **généré aléatoirement** (graine 12345, 10 concepts, 15 arêtes).
C'est un contrôle de **validité logique**, pas de comptage.

---

## 5. TESTS LOGIQUES INDÉPENDANTS R1–R5

### Protocole
Graphe aléatoire reproductible (graine 12345) : 10 concepts, 15 arêtes `est_un`,
6 propriétés. L'oracle naïf calcule la fermeture transitive et l'union des propriétés
des ancêtres. Comparaison systématique sur toutes les paires ordonnées.

L'oracle **exclut le point de départ** : le moteur ne déduit pas la réflexivité
(limite documentée et testée par `U26`). L'oracle respecte ce choix pour rester un oracle
de **transitivité stricte**.

### Résultats

| Règle | Désaccords | Détail |
|---|---:|---|
| **R1** transitivité | **0** | sûreté (jamais de conclusion au-delà de l'oracle) et complétude vérifiées sur 10×10 paires |
| **R2** héritage descendant | **0** | les propriétés héritées du moteur = exactement l'union des propriétés des ancêtres |
| **R3** instanciation de règle | **1** | instance `C1` sur la règle « C1 est_un C0 » → INCONNU, car l'instanciation exigerait `C1 est_un C1` (réflexivité) |
| **R4** identité | **0** | sur les deux paires testées |
| **R5** négation | cohérent | fait `ne_possede_pas` : ACQUIS ; test croisé positif : INCONNU |

### Verdict
Sur le plan **algorithmique**, R1, R2, R4 sont **correctes et complètes** par rapport à
l'oracle. Le seul désaccord (R3) est une **limite de réflexivité déjà connue**, pas un bug.

---

## 6. CONCLUSIONS INCORRECTES QUI PASSENT LES TESTS ACTUELS

C'est le résultat le plus important de l'audit. J'ai cherché des cas où le moteur
**affirme une conclusion fautive** sans que les 26 tests unitaires ni le diagnostic global
ne s'en aperçoivent.

### F1 — Héritage d'une propriété **positive** malgré une négation explicite → INCORRECT

```
canari      est_un                 oiseau
oiseau      possede_propriete      voler
canari      ne_possede_pas_propriete voler
question : canari possede_propriete voler ?
```
- **Obtenu : `DEDUIT`** via `R2_HERITAGE_PROPRIETE_DESCENDANT`.
- **Contradictions détectées par `diagnostics()` : 0.**

Le moteur affirme une propriété **que le système nie explicitement pour le même sujet**.
Le détecteur ne voit rien, car le fait positif n'existe pas en mémoire : il n'est
**déduit**. Le conflit est entre une **déduction** et un **fait nié** — exactement le
cas de figure que la limite L7 (« détection explicite uniquement ») laissait prévoir,
mais ici il ne s'agit pas d'une non-détection : il s'agit d'une **affirmation fautive**.

### F2 — Transitivité prioritaire sur `est_différent_de` → INCORRECT

```
A   est_un            C
C   est_un            B
A   est_différent_de  B
question : A est_un B ?
```
- **Obtenu : `DEDUIT`** via `R1_TRANSITIVITE_EST_UN`.
- **Contradictions détectées : 0.**

R5 (« la présence d'un fait opposé interdit toute conclusion positive ») est **codifiée**
mais elle n'est testée qu'en **dernier** dans `preuve_est_un`, après la transitivité.
Le fait `A est_différent_de B` est donc écrasé par une transitivité pourtant
logiquement incompatible.

### F3c — La relation d'identité n'est pas traitée comme symétrique → INCOMPLET

```
sparrow est_identique_à canari
question : canari est_identique_à sparrow ?
```
- **Obtenu : `INCONNU`.**
- La propagation `sparrow → oiseau` fonctionne (R4), mais la symétrie de la relation
  n'est pas déduite. En logique, `est_identique_à` est symétrique : c'est une
  **incomplétude**, pas une fausseté.

### F5 — Les négations ne sont **pas** héritées → INCOMPLET

```
oiseau  ne_possede_pas_propriete  nager
canari  est_un  oiseau
question : canari ne_possede_pas_propriete nager ?
```
- **Obtenu : `INCONNU`.**
- L'héritage ne remonte que les propriétés **positives**. Une négation parentale n'est
  jamais propagée. C'est cohérent avec une lecture « absence de preuve », mais cela
  signifie que F1 peut se combiner avec F5 pour produire des états incohérents.

### Cas corrects (vérifiés pour contraste)

| Cas | Résultat |
|---|---|
| F4 `poisson possede vit_dans_eau` → `canari possede vit_dans_eau` | **INCONNU** (correct : pas de propagation vers une branche non descendante) |
| F6 double chemin d'héritage | **DEDUIT**, redondant mais correct |

### Synthèse des conclusions

| Cas | Nature | Détecté par les tests actuels ? | Détecté par le diagnostic global ? |
|---|---|---|---|
| F1 héritage vs `ne_possede_pas` | **INCORRECT** | Non | **Non** |
| F2 transitivité vs `est_différent_de` | **INCORRECT** | Non | **Non** |
| F3c symétrie de l'identité | Incomplet | Non | Non (non pertinent) |
| F5 négations non héritées | Incomplet | Non | Non (non pertinent) |

---

## 7. ANOMALIES DE L'AUDITEUR LUI-MÊME (transparence)

L'audit n'est pas exempt de défauts, et les siens doivent être visibles :

| N° | Anomalie de l'auditeur | Correction |
|---|---|---|
| A1 | Regex qui ne tolérait ni les chiffres ni les accents → 2 faux écarts (C6, C7) | Regex corrigé ; les 2 écarts se sont révélés inexistants |
| A2 | Oracle naïf incluant la réflexivité → 3 faux désaccords R1, 1 R2, 1 R3 | Oracle corrigé (exclusion du point de départ) ; les désaccords R1/R2 ont disparu |

**Enseignement :** un outil de vérification doit être vérifié lui-même. Un « écart »
signalé n'est une anomalie que si l'outil est juste.

---

## 8. CONCLUSIONS ET RECOMMANDATIONS POUR V25

### Sur V24 (sans modification)
V24 reste **valide sur les points mesurés** : mémoire, conservation, déductions
positives justifiées, non-propagation abusive, détection des contradictions explicites,
traçabilité. Les deux conclusions incorrectes F1 et F2 sont **réelles mais non détectées**
par le protocole V24 : elles ne remettent pas en cause les chiffres, elles **élargissent
la liste des limites**.

### Corrections à intégrer en priorité dans V25
1. **F1 (priorité haute)** : avant tout héritage, vérifier l'absence de
   `ne_possede_pas_propriete` sur le sujet (ou sur un descendant). En cas de conflit,
   conclure `CONTREDIT`, pas `DEDUIT`.
2. **F2 (priorité haute)** : tester la négation **avant** la transitivité (R5 avant R1),
   ou conclure `CONTREDIT` dès qu'un fait opposé existe, quel que soit le chemin de preuve.
3. **F3c (priorité moyenne)** : implémenter la symétrie de `est_identique_à` comme règle R6,
   avec traçabilité.
4. **F5 (priorité moyenne)** : décider et documenter — soit propager les négations avec
   R7, soit déclarer explicitement que l'héritage est positif uniquement (choix actuel),
   auquel cas V25 doit le formuler et le tester.
5. **Comptage EXP4 / modules** : aucune correction du résultat, seulement une présentation
   explicite (`total = … + déductions` ; nombre de modules mesuré).

### Ces corrections sont-elles compatibles avec l'audit ?
Oui. Aucune ne remet en cause les 71 tests d'expérience, les 26 tests unitaires ni les
28 contrôles. Elles les **complètent** : V25 devra ajouter les tests F1, F2, F3c, F5
comme cas de non-régression.

---

## ANNEXE — Produits de l'audit

| Fichier | Contenu |
|---|---|
| `mec_audit_v24.py` | Script d'audit (lecture seule de V24) |
| `RESULTATS_AUDIT_V24.json` | Résultats structurés (parties A–G) |
| `RAPPORT_AUDIT_V24.md` | Ce rapport |
