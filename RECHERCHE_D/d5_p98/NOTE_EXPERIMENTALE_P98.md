# D5-P98 — Composition falsifiable de relations candidates

**Statut :** expérimental, non validé linguistiquement.  
**Dépendance :** tokenizer de surface P63 et cadres compatibles avec P97.

## Question
Si A partage un cadre avec B et B partage un autre cadre avec C, observe-t-on
directement A et C dans un même cadre sur des phrases TEST jamais utilisées
pour induire les relations ?

## Méthode
1. Dédupliquer et tokeniser TRAIN.
2. Extraire les cadres locaux directionnels.
3. Créer les arêtes de co-occupation A-B, avec cadres et indices de phrases témoins.
4. Composer seulement deux arêtes dont les cadres témoins ET les phrases témoins
   sont disjoints. Cette exigence réduit la réutilisation triviale d'une même
   observation ; elle ne garantit pas une indépendance statistique réelle.
5. Geler les hypothèses A-B-C.
6. Examiner TEST uniquement pour rechercher une co-occupation directe A-C.

## Interprétation autorisée
- PREDICTION_CORROBOREE_DANS_TEST : un cadre direct commun a été observé dans TEST.
- PREDICTION_NON_CORROBOREE_DANS_TEST : aucune corroboration directe trouvée.
- Aucun résultat ne valide une règle grammaticale, une équivalence sémantique ou
  une transitivité générale. Un résultat positif peut être fortuit ; un résultat
  négatif peut dépendre de la couverture du petit corpus.

## Contrôles et limites
Tests synthétiques uniquement ; ils valident le comportement logiciel, pas une
découverte sur le français. Les contrôles vérifient la séparation TRAIN/TEST,
l'absence de mutation du modèle, la déduplication, le rejet des chemins dont
les témoins se chevauchent et un cas de non-transitivité. Une évaluation réelle
exige un corpus autorisé, une séparation par document/source et un banc
d'évaluation externe préenregistré. Aucune promotion automatique.
