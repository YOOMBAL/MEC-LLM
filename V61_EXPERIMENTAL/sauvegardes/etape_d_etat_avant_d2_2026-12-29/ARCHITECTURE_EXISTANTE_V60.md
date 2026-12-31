# ARCHITECTURE EXISTANTE V60 — audit réel (ÉTAPE A de V61)

Audit mécanique des 15 modules de `BASE_V60/modules/` (AST Python : classes, méthodes
publiques, imports, drapeaux) + 19 orchestrateurs (scripts, tests, sessions, aveugles).
Sources : `INVENTAIRE_MODULES_V60.json`, `DEPENDANCES_V60.json`. Aucun module supposé :
tout est relevé.

## 1. Vue d'ensemble (pipeline réel)

```
corpus texte (lignes "ID|TYPE|contenu|source|date")
   │
   ├─ M01 acquisition (242 l.) : analyse des lignes, types FAIT/RELATION/CONCEPT/REGLE/
   │      HYPOTHESE/OPINION/COMMENTAIRE, quantités (dose/seuil), champs "???" incomplets,
   │      fallback générique conservant l'identité du sujet
   ├─ M02 concepts (137 l.) : entités, taxonomie "est_un", catégories
   │
   ▼
M03 mémoire persistante (563 l., classe MemoirePersistante + 2 exceptions) :
      SQLite (7 tables : connaissances, historique, contradictions, predictions,
      resultats, journal, metadonnees) + export JSON + MANIFESTE (empreinte canonique
      du contenu + empreinte export) + sauvegarder/restaurer_sauvegarde +
      verifier_integrite + détection doublons (contenu corroboration / id refus net)
   │
   ├─ M04 structuration (112 l.) : lot de structuration/expérimentations
   ├─ M05 modélisation (126 l.) : modèles causaux (si/sauf, quantitative)
   ├─ M07 apprentissage expérientiel (109 l.) : familles de règles découvertes (V58),
   │      acquisition de règles à partir de paires cause/effet
   ├─ M08 révision (175 l.) : validation/promotion contrôlée (statuts), détection de
   │      conflits OPPOSITION + VALEURS_OPPOSEES + incohérence quantitative, REFUTATION
   ├─ M09 consolidation (145 l.) : fusion des corroborations
   │
   ▼
M06 raisonnement (404 l.) : chaînage avant (profondeur ≤6), statuts utilisables
      vs exclus, contradictions conditionnées vs brutes, quantitatif dose_vs_seuil
      (OUI / NON négatif prouvé / abstention motivée), ENTITE_INCONNUE,
      PREUVES_INSUFFISANTES, CONTRADICTION_NON_RESOLUE ; chaque conclusion porte
      preuves + chemin + limites
   │
   ├─ M10 transfert (181 l.) : mapping structurel isomorphe (rôles agent/prédateur/
   │      ressource/substance), détection de ressemblances superficielles, refus
   │      si rôles manquants
   ├─ M11 dialogue (238 l.) : comprendre() par patrons lexicaux (interrogatifs,
   │      négations simples), repondre(), explication, demande de précision
   └─ M-planification (87 l.) : sous-tâches d'expérimentation
   
M12-a : garde (158 l., fonctions libres) : écritures interdites hors RACINE V60,
      gel du code (modules/sessions/scripts/tests/tests_aveugles + DOSSIERS_GEL),
      baseline historique 6 818 fichiers, vérification d'incréments
M12-b : auditeur indépendant (301 l.) : réplication de mesures, ablations A–J,
      cohérence, signalement de limites
```

**Drapeaux d'ablation câblés** (relevés dans le code) : `ablation_a_memoire` (M03), H/I/J
(`analyse_linguistique`, `gestion_contradictions` M08, `modelisation` M05, raisonnement M06).

## 2. Mécanismes de données (formats réels)

- **CONNAISSANCE** (M00 `creer_connaissance`) : `id, type, source[], session, statut, contenu,
  sujet, predicat, objet, negatif, quantites{}, conditions[], exceptions[], preuves[], limites[],
  domaine_validite, categorie, definition, proprietes{}, version, actif, date, date_acquisition,
  confiance`.
- **STATUTS** : OBSERVATION → ACQUIS → VALIDE/CONFORME ; exclus de déduction : REFUTE, CONTREDIT,
  HYPOTHESE (jamais promotion automatique hypothèse→fait).
- **RÈGLE** : `conditions={"si": [[s,p,o],…], "alors": [s,p,o], "sauf": [[s,p,o],…],
  "quantitatif": "dose_vs_seuil"}`.
- **CORPUS** : lignes canoniques `ID|TYPE|sujet predicat objet|SOURCE|date|` ; types fusionnés
  possibles (`FAIT|COMMENTAIRE` = élément rejeté à la fois) ; provenance = champ source libre
  (texte, sans statut ni empreinte).
- **TRACES** : journal SQL (`OUVERTURE/AJOUT/MODIFICATION/SAUVEGARDE/RESTAURATION/FERMETURE`),
  table `historique` (MODIFICATIONS uniquement), prédictions scellées SHA-256 + chronologie
  sceau<vérité contrôlée.

## 3. Mécanismes linguistiques réels (et leur limite mesurée)

M11 est le SEUL niveau linguistique de V60 : patrons lexicaux d'interrogatifs
(« quel/quelle/quelle toxine/qui/combien/où… »), négations lexicales, extraction d'un sujet par
heuristique. **Mesure V60 (500 cas aveugles internes, run officiel 02:08:01Z)** :
GEN 100/100, DOC 100/100, MUL 100/100, TRA 100/100, **LNG 19/100** — sur 82 formulations
« claires pour un humain » : 10 réponses correctes, 55 demandes de précision, 14 abstentions,
3 réponses affirmatives sans valeur exploitable ; sur 18 ambiguïtés réelles : 9 demandes de
précision correctes, 9 abstentions, **0 fabrication**. Gradient par difficulté entièrement porté
par LNG (81 non-conformes = 100 % LNG). **Aucun niveau sémantique, aucun contexte multiphrases,
aucune résolution de coréférence, aucune composition de réponse libre** n'existent dans V60.

## 4. Mécanismes de vérification réels

- M12-a : gel complet du code (empreintes), blocage de run sur fichier modifié (démontré :
  « BLOCAGE : gel invalide » pendant la campagne), écritures limitées au RACINE.
- M12-b : audit indépendant, ablations A–J, réplication de mesures.
- Sceaux SHA-256 des prédictions posés avant publication des vérités (500 cas) ;
  comparateur à sémantique publiée (FP = affirmation sans preuve attendue ; FN = refus injustifié ;
  clé None = non testée).
- Tests de compatibilité : 180/180 après chaque modification moteur.

## 5. Redondances et essais rapprochés relevés

- Deux mécanismes d'ajout avec contrôle doublon : M03 (persistant) et le banc RAM (mode ram) —
  même API, deux implémentations d'un seul module (pas un doublon inter-modules).
- Règles « standard » dupliquées dans les bancs d'essais (runner 500 : R1-AV/R2-AV/R5-AV
  localement ; sessions via M05/M07) — duplication de FIXTURES de test, pas de logique.
- LNG_FAITS définis localement dans le runner (fixture) ; corpus dans le générateur.
- M-planification n'est pas dans la liste des 12 fonctions historiques mais sert
  l'expérimentation (conservé, aucun doublon avec M04).
- **Numéros de modules M13+ : libres** (aucune occurrence dans le code V60 — vérifié par grep).

## 6. Ce que V60 n'a PAS (constat, moteur d'architecture V61)

1. Aucune analyse grammaticale réelle (temps, structures, quantificateurs, conditions).
2. Aucune représentation du sens (entités/événements/rôles/portée des négations).
3. Aucun contexte multiphrases ni résolution de pronoms/coréférences.
4. Aucune composition de réponse : les réponses M11 sont des gabarits fixes.
5. Aucun mécanisme neuronal (aucune pondération apprise).
6. Aucune vérification pré-réponse cohérente (les vérifications sont post-hoc : tests, audits).
7. Limites mémoire documentées par l'audit étape 9 : pas de statut de source, journal SQL
   ramené en arrière par restauration physique, `historique` vide hors modifications,
   manifeste non régénéré par `restaurer_sauvegarde`, reprises à identifiants identiques.
