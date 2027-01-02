# D5-P99 — Généralisation par chemins multi-relations

**Statut :** expérimental ; aucune découverte linguistique validée.

## Question
Des co-occupations de cadres apprises séparément peuvent-elles conduire à
prédire une co-occupation directe entre deux formes qui ne sont pas directement
reliées dans TRAIN ?

## Protocole
- Réutiliser le graphe de co-occupation P98 appris exclusivement sur TRAIN.
- Énumérer des chemins simples de 2 à 5 arêtes au maximum.
- Exiger que chaque arête du chemin ait des cadres témoins et des phrases
  témoins disjoints de toutes les autres arêtes du même chemin.
- Écarter les extrémités déjà directement reliées dans le graphe TRAIN.
- Geler les hypothèses, puis chercher uniquement une co-occupation directe
  entre les extrémités dans TEST.
- Garder les non-corrobérations et l'empreinte des jeux de données.

## Ce que le résultat signifie
Une corroboration signifie uniquement qu'un cadre commun a été observé dans
TEST pour les deux extrémités. Elle ne prouve ni transitivité, ni catégorie
grammaticale, ni relation de sens, ni règle générale du français.

L'indépendance des témoins est une contrainte opérationnelle sur les exemples
et cadres identifiés ; elle ne garantit pas l'indépendance statistique, car des
phrases peuvent provenir d'une même source ou d'un même phénomène linguistique.

## Limites
Les tests sont synthétiques et conçus pour vérifier le code. Une découverte
requiert un corpus autorisé, un découpage par document et source, des contrôles
négatifs, un banc externe indépendant et une réplication humaine.
Aucune promotion automatique n'est possible.
