# Note expérimentale P103 — comparaison d'hypothèses concurrentes

## Objectif
Comparer plusieurs affinements candidats sur les mêmes observations de validation et rendre visibles leurs contradictions et désaccords, sans choisir automatiquement un gagnant.

## Méthode
P103 reçoit des candidats déjà construits et un ensemble de cas de validation. Il applique les conditions orthographiques supportées (initiale et finale) uniquement lorsque l'antécédent est présent. Pour chaque candidat, il compte les cas couverts, les témoins et les contre-exemples, puis calcule une précision descriptive. Il identifie aussi les différences de couverture entre candidats.

## Garde-fous
- Aucun candidat n'est créé, réécrit, supprimé ou promu.
- La validation n'est pas utilisée pour l'induction.
- Aucun classement global n'est produit, car des candidats peuvent couvrir des sous-ensembles différents.
- Les conditions non prises en charge sont signalées comme non évaluables.
- Une absence de contre-exemple observé n'est pas une validation scientifique.

## Limites
Les observations restent fournies par l'appelant. Les références ne prouvent pas l'authenticité ni l'indépendance réelle des sources. Les tests sont synthétiques et n'établissent aucune découverte grammaticale sur le français. Les règles évaluées restent des hypothèses orthographiques simplifiées.

## Résultat attendu
Un tableau de comparaison traçable qui expose les cas contradictoires et les désaccords entre hypothèses, laissant la décision à une procédure humaine et à des données indépendantes.
