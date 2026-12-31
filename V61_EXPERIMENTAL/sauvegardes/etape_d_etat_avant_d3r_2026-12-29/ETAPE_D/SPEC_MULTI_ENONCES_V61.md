# SPÉCIFICATION DE LA REPRÉSENTATION MULTI-ÉNONCÉS — ÉTAPE D (V61)

**Statut** : spécification de préparation (D0) — rien d'implémenté. Le schéma `REP_SEMANTIQUE_V61` v1.0.0 n'est **pas modifié** : un texte multi-phrases est représenté par **une seule REP** dont les sections cumulent toutes les phrases, complétée par deux extensions de métadonnées (ci-dessous) qui n'affectent aucune section existante.

## 1. Entrée

- `texte` : chaîne multi-phrases (ou liste de phrases). Découpage en phrases : ponctuation forte (. ! ?) ; chaque phrase reçoit un numéro `P1, P2, P3…`.
- `etat_dialogue` (structure interne M15, hors schéma) :
  - `phrases[]` : liste ordonnée des phrases traitées ;
  - `registre_entites[]` : {identifiant REP, nom, categorie, genre, nombre, `phrase_intro` (Pn), `derniere_mention` (Pn), `salience` (score interne, scores uniquement — jamais une décision de vérité)} ;
  - `demandes_precision[]` : ambiguïtés non résolues reportées.

## 2. Représentation (une REP par texte)

- Sections A–J **cumulées sur tout le texte** : entités de toutes les phrases, événements numérotés dans l'ordre global de lecture (`ordre_chronologique` global croissant), relations, conditions, quantités, interrogations, comparaisons, incertitudes.
- `metadonnees.phrase_originale` = texte intégral ; `metadonnees.reprise_textuelle` = identique (R6) ; **`metadonnees.liste_phrases`** = [« P1 : … », « P2 : … »] (extension de métadonnées, ajoutée sans toucher aux sections).
- Chaque événement, entité ou référence porte (hors schéma, dans les traces D) son **`phrase_source`** (Pn) pour l'auditabilité ; dans la REP strictement conforme, la provenance reste dans `provenance` des entités (déjà prévue par le schéma).

## 3. Coréférence inter-phrases (M15)

- Un pronom de Pk est résolu parmi les entités introduites/mentionnées dans P1…Pk-1 (linéarité élargie au texte) + les entités de Pk déjà introduites.
- Critères déclarés (ordre) : accord (genre, nombre) → catégorie (animé/objet/lieu) → rôle plausible (sémantique du verbe) → récence/salience → continuité thématique sur connecteur (puis, ensuite, donc).
- Aucun candidat compatible → statut `INCONNU` + incertitude `information_absente` ; plusieurs candidats sans critère tranchant → statut `AMBIGU` + candidats conservés + incertitude `ambiguite_referentielle` avec `decision: demander_precision`. **Jamais d'invention.**
- Pronoms couverts (liste addendum) : il, elle, ils, elles, le, la, les, lui, leur, en, y, son, sa, ses, celui-ci, celle-ci, ce dernier (+ extensions : ceux-ci, celles-ci, ma/mon/mes, notre/nos).
- Cas particulier : `y` existentiel (« il y a ») n'est PAS anaphorique (cf. EVL-083) ; « celui-ci/celle-ci/ce dernier » → récence immédiate du référent de même genre.

## 4. Mesure (addendum §3) — les six compteurs

Calculés sur les références des cas multi-phrases du banc figé (15 textes) :
1. résolues correctes ; 2. ambiguës correctement conservées ; 3. inconnues correctement signalées ; 4. incorrectement résolues (faux résolus, listés une à une) ; 5. erreurs de changement de référent (mauvais antécédent plausible choisi) ; 6. pertes de contexte entre phrases (antécédent disponible dans P< k mais non porté). Une résolution d'une référence attendue AMBIGUE ou INCONNUE compte dans le compteur 4.
