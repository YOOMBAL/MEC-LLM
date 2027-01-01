# D5-P66 — Induction de motifs lexicaux contigus

**Statut : extraction de répétitions lexicales exactes ; pas d'abstraction grammaticale.**

## Question
Peut-on extraire automatiquement des séquences contiguës récurrentes à partir de phrases brutes, sans catégories grammaticales ni lexique préétabli, puis les retrouver dans un contexte différent ?

## Méthode
Le système énumère des séquences contiguës de tokens de tailles configurables. Le support d'un motif est le nombre de phrases TRAIN distinctes qui le contiennent, et non le nombre total de répétitions internes. Les motifs sont ensuite ordonnés par longueur et support ; un motif plus court est masqué seulement s'il est inclus dans un motif plus long ayant le même support.

Le contrôle recherche les motifs appris dans une phrase nouvelle. Aucun label grammatical ni sens n'est fourni.

## Démonstration
Le motif lexical `mange` apparaît dans trois phrases TRAIN distinctes. Il est retrouvé dans « Un élève mange une pomme », alors que le contexte complet n'a pas été vu.

## Limites
Il s'agit d'une répétition de forme, pas d'une règle abstraite. Le système ne sait pas que `mange` est un verbe, ne relie pas les participants à l'action, ne traite pas la synonymie et ne généralise pas à un mot nouveau. Un motif fréquent peut être banal ou accidentel.

## Suite
P67 devra comparer motifs exacts, cadres positionnels P63/P65 et baselines aléatoires sur des corpus plus grands, puis vérifier si des représentations abstraites peuvent être proposées sans être introduites par le développeur.
