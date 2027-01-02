# D5-P91 — Audit de recouvrement textuel entre documents

## Objectif
Repérer les documents d'évaluation qui partagent du texte identique ou des séquences
lexicales longues, afin de ne pas compter naïvement une copie comme une confirmation
indépendante.

## Mesures
- Normalisation Unicode, casse et accents.
- Phrases normalisées exactement communes.
- Jaccard des n-grammes de tokens.
- Containment : part des n-grammes du plus petit document retrouvée dans l'autre.
- Indicateurs descriptifs de source URL et de créateur identiques.

## Statuts
- `DOUBLON_TEXTUEL_EXACT`
- `CHEVAUCHEMENT_TEXTUEL_ELEVE_A_EXAMINER`
- `CHEVAUCHEMENT_TEXTUEL_MODERE_A_EXAMINER`
- `CHEVAUCHEMENT_TEXTUEL_FAIBLE_DETECTE`
- `DONNEES_TEXTUELLES_TROP_COURTES`

Un signal élevé ou modéré impose une revue humaine. Le module n'exclut aucun document
et ne déclare jamais les documents indépendants.

## Utilisation
```python
from RECHERCHE_D.d5_p91.audit_independance_documentaire import (
    auditer_independance_documentaire,
)
rapport = auditer_independance_documentaire(documents_evaluation)
```
Entrée attendue : documents avec `document_id` et `phrases` (liste de textes).
Le rapport ne reproduit pas les phrases sources ; il conserve les identifiants,
les métriques et les empreintes SHA-256.

## Limites scientifiques
Une absence de recouvrement lexical n'établit pas l'indépendance éditoriale.
Les paraphrases profondes, traductions et sources communes indirectes peuvent
échapper à cette méthode. Les seuils sont heuristiques. Le détecteur mesure un
recouvrement de surface, pas le plagiat ni la parenté sémantique.
