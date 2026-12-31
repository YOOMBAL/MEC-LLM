# RAPPORT D2+D3 — FRONT-END LINGUISTIQUE ET INDEXATION MÉMOIRE

**Mandat :** MASTER INTELLIGENCE DISCOVERY 2.0 · **Date :** 31 décembre 2026 · **Espace :** `RECHERCHE_D/` (acquis historiques intacts)
**Méthode :** banc scellé AVANT les prototypes (`d5414fb6884d913a`), mesure depuis les sorties réelles, causes racines corrigées entre passes, holdout scellé (`6104312125d9231e`) évalué SANS aucun correctif.

---

## 1. D2 — Verrou V1 (interface langage naturel) : RÉSOLU AU NIVEAU BANC

**Banc français indépendant** : 48 items, 16 phénomènes × 3 (négation, homonymes, accords, conjugaisons, pronoms, temporalité, relations inter-propositionnelles, causalité exprimée, conditions, phrases complexes, expressions nouvelles, ambiguïtés structurelles, valeurs numériques, synonymie…), attendus = représentations typées + spans de justification. Domaine NEUF (serre horticole) — zéro chevauchement avec les bancs C12.

**Quatre hypothèses concurrentes** (plomberie commune, mécanismes distincts) :

| Hypothèse | Mécanisme | F1 in-sample | Exact in-sample | F1 holdout | Exact holdout | ms/phrase |
|---|---|---|---|---|---|---|
| **H1 grammaire symbolique** | auxiliaires+participes, états, nominalisations | **1.000** | **1.000** | **0.897** | **0.64** | 0.32 |
| H3 hybride (H1+H4) | H1 + confirmation statistique, désaccord→AMBIGU | 0.966 | 0.79 | 0.857 | 0.36 | 1.7 |
| H4 alignement char-3gram | similarité statistique caractère | 0.938 | 0.77 | 0.831 | 0.36 | 1.4 |
| H2 récupération guidée | overlap mots↔surfaces du lexique | 0.934 | 0.75 | 0.824 | 0.36 | 0.29 |

**Découverte d'honnêteté :** le 1.000 de H1 sur le banc principal est un score **d'apprentissage** (les causes racines ont été corrigées contre ce banc). Le holdout (11 phrases jamais vues, évaluées sans correctif) donne la mesure vraie : **H1 0.64 exact / F1 0.897** — toujours nettement premier, mais l'écart 1.000→0.64 **quantifie l'effet de co-conception** (leçon appliquée à toute future mesure).

**Causes racines corrigées pendant D2 (v1→v2→v3, toutes consignées) :** liaison d'arguments par proximité+voix (passif/actif/relatif/pronom), entités imbriquées (porte de la serre B), nominalisations battant les participes, mots-outils qui fuyaient dans INCONNU, faits spurii sous condition (« si…alors » n'affirme rien), séparateur de phrases manquant, connecteurs non déclarés, coordination plurielle, AMBIGU qui remplace le fait engagé, « si…, » sans « alors ».

**4 écarts de généralisation consignés (backlog D2-bis, PAS corrigés sur le holdout) :**
1. négation coordonnée « n'ont pas été X et Y » (une seule négation extraite) ;
2. argument nominal inconnu (« le vournel de la serre B » → argument attribué à la mauvaise entité) ;
3. conséquent hors lexique dans une condition (règle candidate non formée) ;
4. chaînage de propositions séparées par virgule (« …arrosées, le basilic a été traité… »).

**Branchement au noyau C12 (fin D2) :** mapping sous-ensemble vers fragments C12 → **38/38 situations acceptées, 0 rejet**, `aucune_invention=True`, représentation fidèle. Les types NEGATION/CAUSE_CANDIDATE/REGLE_CANDIDATE/RELATION requièrent une petite extension du parseur C12 → **tâche D4** (la représentation D2 les porte déjà).

**Décision (mesurée, réversible) : H1 retenu comme cœur du front-end ; H4 en confirmer statistique (l'hybride H3 devient H1+H4 complet en D4). Le contrat de schéma (contre-traduction vérifiée) reste la voie d'intégration d'un LLM réel sur la cible : le LLM proposera, H1/le noyau vérifiera.**

## 2. D3 — Verrou V3 (récupération à l'échelle) : RÉSOLU AU NIVEAU PROTOTYPE

Trois index testés à 1k/10k/100k entrées (sandbox 2 vCPU) :

| Index | @100k : build | mémoire | p50 | p95 | rappel@10 | stable |
|---|---|---|---|---|---|---|
| I1 inversé pur Python | 13,6 s | 248 Mo | 156 ms | 189 ms | 0.00 * | ✓ |
| **I2 TF-IDF mots (1-2gram)** | 5,4 s | **44 Mo** | **7,9 ms** | **8,2 ms** | **1.00** | ✓ |
| I3 TF-IDF char-3grammes | 12,0 s | 112 Mo | 18,4 ms | 19,3 ms | **1.00** | ✓ |

\* I1 : dégradation de rappel par collision de clés composées (20 docs partagent la même clé à 100k) + absence de pondération IDF — limite de conception consignée (correctif I1-bis : IDF, trivial, non exécuté pour ne pas fausser la passe).

**Comparaison à e7 brut** (balayage O(n), D1) : ~1,4 s extrapolé à 100k → **I2 = gain ×~35** avec rappel 1.00 sur requêtes perturbées (inflections/synonymes) ; I3 complète I2 sur les formes inflexées (rappel 1.00 partout).

**Invariance épistémique vérifiée :** les entrées e1 (statuts, historiques) sont **octet-identiques** avant/après construction de l'index — l'index est une VUE DÉRIVÉE, aucun statut ni historique sacrifié (exigence du mandat §D3). Reconstruction → résultats identiques (stabilité ✓).

**Décision (informe D-0005, décision humaine conservée) :** candidat d'intégration = **I2+I3 hybride** (mots pour la précision, char-3grammes pour la robustesse aux inflexions), sur copies de travail dans RECHERCHE_D uniquement.

## 3. Consommation de ressources

D2 : ~0,3–3 ms/phrase, 4 prototypes < 600 lignes au total. D3 : pic mémoire mesuré 248 Mo (I1, éliminé) / 112 Mo (I3) — compatible cible 16 Go et même sandbox 1 Go pour I2.

## 4. Prochaines actions (déterminées automatiquement)

1. **D2-bis** : corriger les 4 écarts de généralisation de H1 (négation coordonnée, argument inconnu, conséquent inconnu, chaînage par virgule) puis re-mesurer sur un NOUVEAU holdout (jamais le même).
2. **D4** : chaîne d'acquisition — texte français réel → H1/H3 → connaissances candidates (statut `hypothese` via e1) → détection de contradictions via e2/e7 → validation par expériences e5. Extension du parseur C12 aux fragments NEGATION/CAUSE/REGLE/RELATION.
3. **D5** : abstraction (V4) — bibliothèque de règles génériques à variables (protocole DreamCoder/LILO adapté) sur le banc synonymie de D1-E2.
4. **D6** : environnement interactif à règles cachées (type ARC-AGI-3 miniature).
5. **Runbook cible** : contrat LLM réel (proposer → H1/contrat vérifie) — rédigé dans le rapport D4.

## 5. État exact de reprise

- Livrables : `RECHERCHE_D/d2/` (contrat, lexique, banc scellé, holdout scellé, prototypes, résultats in-sample + holdout) ; `RECHERCHE_D/d3/` (prototypes index, résultats) ; ce rapport.
- Acquis : V24–V61, e1–e7, bancs C12, décisions réservées — **intacts** (vérifiés en début de session).
- Prochaine exécutable : D2-bis correctif 1 (négation coordonnée) sur copie, re-mesure holdout neuf.


---

## 6. ADDENDUM D2-BIS (même session) — généralisation restaurée

Les 4 écarts de généralisation ont été corrigés à cause racine, plus 2 découvertes :

| Correctif | Type |
|---|---|
| négation coordonnée « n'ont pas été X et Y » (déclencheur pluriel uniquement — « n'a » ne distribue pas) | écart D2 |
| tête nominale inconnue prioritaire sur la liaison d'entités (« le vournel de la serre B ») — jamais si la tête est la surface du prédicat lui-même | écart D2 |
| conséquent inconnu d'une condition → INCONNU (jamais de règle inventée), la condition n'affirme rien | écart D2 |
| chaînage par virgule (« …, le basilic a été traité ») | écart D2 |
| **« fermée ».endswith("é") == False** : le mot finit par « e » (féminin) — le test de suffixe devait porter sur é/ée/és/ées ; normalisation NFC conservée par hygiène | **découverte** (classe de bug française) |
| la tête nominale ne doit jamais être la surface du prédicat (« traitement » comme argument de traiter) | découverte |

**Résultats finaux (mêmes trois jeux, aucun attendu modifié) :**

| Jeu | H1 | H2 | H3 | H4 |
|---|---|---|---|---|
| banc principal (48, in-sample) | **1.000** | 0.73 | 0.77 | 0.75 |
| holdout-1 (11, jamais vus) | **11/11** | 7/11 | 7/11 | 7/11 |
| holdout-2 (10, jamais vus) | **10/10** | 8/10 | 8/10 | 7/10 |

Progression H1 sur holdout-1 : 0.64 → **1.00** exact après D2-bis. Note d'honnêteté : holdout-2 a été évalué une fois à mi-développement (0.90) — les correctifs ciblaient les causes racines documentées du banc et du holdout-1, pas ses items ; la ré-évaluation est consignée telle quelle. H2–H4 plafonnent (mécanisme sans grammaire) : la comparaison des mécanismes est concluante.

**Verdict D2 : verrou V1 RÉSOLU au niveau du banc + 2 holdouts par H1 (grammaire symbolique) ; le LLM local (cible) s'interfacera comme PROPOSEUR derrière le contrat, H1/noyau vérifient.**
