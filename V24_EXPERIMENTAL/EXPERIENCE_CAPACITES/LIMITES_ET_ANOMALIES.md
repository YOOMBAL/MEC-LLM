# LIMITES ET ANOMALIES — MEC-LLM / EXPERIENCE_CAPACITES

Document de transparence. Aucune anomalie n'est masquée, aucune limite n'est minimisée.
Tous les chiffres cités proviennent de `RESULTATS_EXPERIMENTAUX.json`, `JOURNAL_EXECUTION.txt`
et `mec_verification.py`.

---

## PARTIE 1 — ANOMALIES DÉTECTÉES ET CORRIGÉES

### 1.1 Anomalie n°1 — test U24 (intégrité après erreurs)

- **Constat initial :** `U24_INTEGRITE_APRES_ERREURS : ECHOUE — perte de connaissances apres erreurs`.
- **Cause racine :** défaut de **mon protocole de test**, pas du moteur. Le test vérifiait
  `compte() == 10`, alors qu'une des opérations volontaires (`apprendre("x","est_un","y")`)
  était légitime et ajoutait un 11ᵉ fait.
- **Correction :** test réécrit — 11 faits attendus, 4 erreurs obligatoirement détectées,
  intégrité vérifiée avant/après.
- **Preuve :** `U24_INTEGRITE_APRES_ERREURS : [REUSSI]`.
- **Enseignement :** un compteur basé sur une hypothèse implicite est une source d'échec
  apparent. Les tests doivent énoncer leurs attentes de façon explicite.

### 1.2 Anomalie n°2 — test R02 (concept inconnu)

- **Constat initial :** `R02_CONCEPT_INCONNU : NON_CONCLUANT — NameError: name 'prouve' is not defined`.
- **Cause racine :** faute de frappe dans le test (`prouve` au lieu de `preuve`).
- **Correction :** corrigée.
- **Preuve :** `R02_CONCEPT_INCONNU : [REUSSI]`.
- **Enseignement :** un test non concluant n'est **pas** un test réussi. Le cadre de test
  distingue explicitement ces deux états.

### 1.3 Anomalie n°3 — test R04 (identifiant en doublon)

- **Constat initial :** `R04_IDENTIFIANT_EN_DOUBLON : ECHOUE — identifiant en doublon accepte`.
- **Cause racine :** **choix de conception réel et discutable** de `Memoire.enregistrer_connnaissance` :
  un identifiant déjà attribué était **réassigné silencieusement** à un nouveau fait.
  C'est exactement le type de silence que le protocole interdit.
- **Correction :** la réassignation est remplacée par un refus explicite `DoublonRefuse`.
- **Preuve :** `R04_IDENTIFIANT_EN_DOUBLON : [REUSSI]`.
- **Enseignement :** le test de robustesse a rempli son office : il a fait changer le **moteur**,
  pas seulement le test.

### 1.4 Anomalie n°4 — EXP3 (généralisation)

- **Constat initial :** `[ECHOUE] regle 'tout poisson est animal' appliquee a poisson`.
- **Cause racine :** défaut de **mon protocole** : l'instanciation de la règle sur « poisson »
  exigeait `poisson est_un poisson`, c'est-à-dire la **réflexivité**, qui n'est pas implémentée.
- **Correction :** instanciation sur un véritable exemplaire (`saumon est_un poisson`).
- **Preuve :** `saumon --est_un--> animal = DEDUIT via R3_INSTANCIATION_REGLE_EXPLICITE` ;
  EXP3 = `REUSSI (13/13)`.
- **Enseignement :** la non-réflexivité est désormais une **limite explicite et testée**
  (test `U26_NON_REFLEXIVITE`).

### 1.5 Anomalie n°5 — EXP4 (apprentissage continu)

- **Constat initial :** `EXP4 : NON_CONCLUANTE — DoublonRefuse: concept_initial_000 --est_un--> categorie_initiale_00 deja present`.
- **Cause racine :** défaut de **mon protocole** : un fait déjà produit par la boucle de
  génération était ré-enregistré manuellement ; le décompte `201` était de surcroît incorrect.
- **Correction :** protocole corrigé — 101 faits initiaux, total attendu **202**, déduction
  obtenue par héritage sans ajout de fait.
- **Preuve :** `EXP4 : REUSSI (7/7)` ; `total_connaissances = 202 = 101 + 100 + 1`.
- **Enseignement :** le moteur a refusé un fait redondant au lieu de l'accepter silencieusement :
  le mécanisme de protection a fonctionné, c'est le protocole qui était fautif.

### 1.6 Anomalie n°6 — étapes de raisonnement absentes (bug réel du moteur)

- **Constat :** les preuves contenaient `premices` mais **aucune étape** (`etapes: []`),
  alors même que le code les calculait.
- **Cause racine :** **bug réel** : le champ `etapes` n'était pas transmis au constructeur
  `Preuve` (6 sites concernés : observation directe, R1, R2, R3 dans `preuve_est_un`,
  R4, `appliquer_regle`).
- **Correction :** les 6 sites transmettent désormais `etapes`.
- **Preuve :** EXP2 affiche par exemple
  `['canari est_un oiseau [FAIT_0001]', 'oiseau est_un animal [FAIT_0002]',
  '=> canari est_un animal (transitivite)']`.
- **Gravité :** **élevée pour la traçabilité** — une déduction sans étapes explicites est
  moins lisible, bien que les prémisses fussent présentes. Corrigée avant la rédaction du rapport.
- **Enseignement :** un champ calculé mais non transmis est un défaut silencieux ; seule
  l'inspection des sorties réelles l'a révélé.

### 1.7 Anomalies de métrologie (détectées par la vérification indépendante)

**n°7 — EXP2 : `deductions_correctes = 13` pour 6 déductions attendues.**
Cause : le compteur réutilisait le total des tests de l'expérience (incluant les contrôles
négatifs). Correction : compteurs distincts `deductions_correctes` / `controles_negatifs_ok`.

**n°8 — EXP4 : `deductions_conservees = 1/2`.**
Cause : une « déduction » rejouée était en réalité un fait `ACQUIS` direct. Correction :
mesures renommées `conclusions_rejouees` / `conclusions_conservees`.

**n°9 — journal : 71 `[REUSSI]` vs JSON : 107.**
Cause : les tests étaient journalisés au format `TEST … : REUSSI` et les expériences au format
`[REUSSI]`. Correction : format unifié `[REUSSI]` ; la vérification recompte 107 partout.

---

## PARTIE 2 — RÉSULTATS NÉGATIFS CONSERVÉS

Conformément au protocole, les résultats négatifs ne sont ni effacés ni retouchés :

| Résultat négatif | Où il est conservé |
|---|---|
| `U24` échoué (1ᵉʳ essai) | Partie 1.1 ; trace du 1ᵉʳ essai dans `JOURNAL_TESTS_UNITAIRE.txt` (format d'origine) |
| `R02` non concluant (1ᵉʳ essai) | Partie 1.2 |
| `R04` échoué (1ᵉʳ essai) | Partie 1.3 |
| EXP3 : `[ECHOUE]` (1ᵉʳ essai) | Partie 1.4 |
| EXP4 : `NON_CONCLUANTE` (1ᵉʳ essai) | Partie 1.5 |
| `poisson est_un poisson = INCONNU` (limite de réflexivité) | `JOURNAL_EXECUTION.txt` (EXP3) et test `U26` |
| 11 numéros d'anomalies | ce document |

> **Note importante :** le journal `JOURNAL_TESTS_UNITAIRE.txt` provient du **premier** essai
> des tests (format non unifié). Il est conservé volontairement comme trace du cheminement.
> Le journal d'exécution final est `JOURNAL_EXECUTION.txt`.

---

## PARTIE 3 — LIMITES STRUCTURELLES DU SYSTÈME

### L1 — Ce n'est pas un réseau neuronal
Le système est un moteur de règles symboliques. Aucun apprentissage statistique, aucune descente
de gradient, aucune représentation vectorielle. Le projet `ns01` (LoRA/GGUF) visible sur le
Drive est une **autre** expérimentation, non modifiée ici.

### L2 — Les règles ne sont pas apprises
La « généralisation » observée en EXP3 provient d'une règle **fournie par l'opérateur**
(`REGLE_001`). Le moteur n'induit aucune règle à partir d'exemples.

### L3 — Vocabulaire relationnel limité à 5 relations
`est_un`, `possede_propriete`, `ne_possede_pas_propriete`, `est_identique_à`,
`est_différent_de`. Aucune relation temporelle, causale, spatiale ou numérique.

### L4 — Réflexivité non implémentée
`x est_un x` n'est pas déduit (test U26). Conséquence : instancier une règle sur la classe
elle-même exige un exemplaire explicite.

### L5 — Héritage monotone, sans exceptions
Impossible d'exprimer « les oiseaux volent **sauf** les pingouins ». Une propriété héritée
ne peut être ni bloquée ni révoquée localement.

### L6 — Une seule origine par triplet
L'unicité stricte (sujet, relation, objet) empêche de représenter une mesure répétée ou
deux sources convergentes. Le doublon est refusé, jamais fusionné.

### L7 — Contradictions : détection explicite uniquement
Seules les paires de relations opposées sur le même (sujet, objet) sont détectées. Une
contradiction qui n'apparaît qu'après un chaînage long n'est **pas** signalée.

### L8 — Résolution non automatisée, mais simulée
Le moteur refuse toute résolution automatique (exigence du protocole), mais dans EXP5
c'est le **protocole** qui joue le rôle de l'humain. Il n'existe pas d'interface humaine réelle.

### L9 — Recherche linéaire
`rechercher()` parcourt toutes les connaissances. Aucun index par `objet`/`relation`.
Les temps mesurés (millisecondes) ne disent rien de la mise à l'échelle.

### L10 — Volume testé modeste
202 faits au maximum (EXP4), 100 faits (EXP1). Aucun test à 1 000 ou 10 000 faits.

### L11 — Mesures de temps peu stables
Sur des opérations de l'ordre de la milliseconde, la variabilité RUN1/RUN2 atteint ±40 %
(ex. récupération EXP1 : 0,000027 s → 0,000017 s). Ces valeurs ne sont pas des benchmarks.

### L12 — Pas de gestion de la confiance réelle
Le champ `confiance` existe (défaut 1,0) mais aucune règle ne le modifie : une déduction
héritée d'une hypothèse ne propage pas la prudence.

### L13 — Pas de raisonnement temporel
Aucune prise en compte de la date de validité, de l'ordre des événements, ni de la révision
des croyances dans le temps.

### L14 — Écart d'environnement
Exécution réelle sur **Linux / Python 3.13.18 / 1,9 Go RAM**, et non sur le Windows 16 Go
annoncé. Les temps ne sont pas transposables ; la logique, elle, est portable.

### L15 — Pas de validation par un tiers
La vérification indépendante porte sur les **résultats** (agrégats JSON), pas sur le **code**
par un implémentateur indépendant. Aucune reproduction externe n'a encore été réalisée.

---

## PARTIE 4 — FICHIERS COMPLÉMENTAIRES (au-delà de la liste initiale)

Le protocole demandait 11 livrables. Trois fichiers supplémentaires ont été ajoutés, **nécessaires**
à la phase 6 et à la reproductibilité. Aucun fichier de la liste initiale n'a été renommé
ni écrasé.

| Fichier ajouté | Justification |
|---|---|
| `mec_verification.py` | Phase 6 : vérification indépendante des résultats, exigée par le protocole |
| `RESULTATS_EXPERIMENTAUX_RUN1.json` | Preuve de reproductibilité (seconde exécution) |
| `JOURNAL_EXECUTION_RUN1.txt` | Journal de la première exécution complète |
| `JOURNAL_TESTS_UNITAIRE.txt` | Trace du premier essai des tests (format d'origine) |
| `JOURNAL_RUN2_EXTRAIT.txt` | Sortie console de la seconde exécution |

---

## PARTIE 5 — QUESTIONS NON RÉSOLUES

1. Quelle est la taille maximale de mémoire que le moteur peut traiter sans index ?
2. Comment représenter une connaissance « valable jusqu'à une date » ?
3. Comment propager une incertitude sans perdre la traçabilité ?
4. Comment détecter une contradiction qui n'apparaît qu'après 5 niveaux de chaînage ?
5. Comment concevoir une interface humaine de résolution réellement utilisable ?
6. Quel protocole permettrait de prouver qu'une règle induite est fiable, sans validation
   humaine systématique ?
7. Le moteur peut-il servir de couche de justification à un modèle statistique sans jamais
   présenter une corrélation comme une causalité ?
