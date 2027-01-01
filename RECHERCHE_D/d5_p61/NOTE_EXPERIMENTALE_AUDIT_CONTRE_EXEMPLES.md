# D5-P61 — Audit des règles face aux contre-exemples

**Statut : mécanisme expérimental synthétique ; aucune validation linguistique indépendante.**

## Question

Lorsqu'une observation nouvelle contredit une règle apprise, le système doit-il conserver sa prédiction, réécrire la règle, ou signaler explicitement l'invalidation ?

## Choix de conception

P61 apprend les règles uniquement sur TRAIN en réutilisant l'inducteur P57. Un lot distinct de contre-exemples est ensuite utilisé pour auditer les règles :
- une règle qui correspond à un contre-exemple portant un autre label est marquée `REJETEE_CONTRE_EXEMPLE` ;
- une règle sans contradiction observée est marquée `NON_CONTREDITE_NON_VALIDEE` ;
- les empreintes SHA-256 identifient le contenu logique de chaque règle ;
- aucune règle n'est réécrite et aucun réapprentissage n'est effectué ;
- les prédictions sont recalculées avec les seules règles non contredites, ce qui peut provoquer une abstention.

## Résultat démontré par les tests

Les tests vérifient l'invalidation ciblée, la stabilité des empreintes, l'absence de modification des règles originales, l'abstention potentielle et le refus de toute promotion automatique au statut « validée ».

## Limites

Les caractéristiques et labels sont déjà structurés et les labels sont des annotations externes. P61 ne découvre pas les relations depuis des phrases françaises, ne construit pas seul les caractéristiques et ne propose pas de règle de remplacement. Un contre-exemple unique suffit à invalider une règle correspondante dans ce protocole strict ; il ne prouve pas que l'annotation contradictoire est correcte. Une procédure humaine ou indépendante doit examiner les données et toute révision ultérieure.

## Suite nécessaire

P62 devra comparer plusieurs stratégies de traitement des contradictions (abstention stricte, partitionnement conditionnel proposé mais non promu, et maintien sous réserve) sur des partitions distinctes, avec coûts explicites des fausses affirmations et des abstentions. Aucune stratégie ne devra s'auto-valider sur son propre jeu de génération.
