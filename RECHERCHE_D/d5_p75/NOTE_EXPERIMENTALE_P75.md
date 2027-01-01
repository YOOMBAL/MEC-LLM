# D5-P75 — Note expérimentale

Date : 2027-01-01

## Question

Les classes produites par P74 sur TRAIN réapparaissent-elles lorsque P74 est exécuté séparément sur des phrases TEST tenues à part ? Cette stabilité dépasse-t-elle celle d'un contrôle qui conserve les mots mais détruit leur ordre ?

## Protocole logiciel

- Refuser les phrases normalisées identiques entre TRAIN et TEST.
- Appliquer P74 à TRAIN seul.
- Appliquer P74 séparément à TEST pour une comparaison indépendante, sans réinjecter les résultats dans TRAIN.
- Extraire les paires internes aux classes candidates et calculer leur Jaccard.
- Permuter les tokens phrase par phrase, de façon déterministe et reproductible, en conservant les sacs de mots et longueurs.
- Refaire les deux inductions sur les partitions permutées et comparer leur Jaccard au Jaccard original.
- Conserver les empreintes des quatre partitions et la graine de permutation.

## Contrôle synthétique

Les fixtures construisent des environnements répétés pour « chat » et « chien », avec des phrases distinctes entre TRAIN et TEST. Le contrôle par permutation sert à vérifier que la mesure n'est pas simplement due à la présence des mêmes mots et aux longueurs des phrases.

## Interprétation autorisée

Un Jaccard original supérieur au Jaccard permuté montre, sur cette fixture uniquement, que les contextes ordonnés produisent des candidats plus reproductibles que le sac de mots sans ordre.

Cela ne démontre aucune catégorie grammaticale, aucun sens, aucune compréhension du français et aucune généralisation à une source indépendante. Les annotations indépendantes et la validation sur un corpus réel restent absentes.
