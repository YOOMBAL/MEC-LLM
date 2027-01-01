# D5-P92 — Témoins placebo de corpus

## Question
Le signal comparatif observé dépend-il de l'ordre local des mots, ou apparaît-il
aussi après destruction de cet ordre tout en conservant les fréquences lexicales ?

## Protocole
- Exécute P89 sur le corpus observé.
- Produit au moins 19 témoins déterministes.
- Permute les tokens à l'intérieur de chaque phrase, sans changer leur multiensemble.
- Conserve les frontières de phrases et les identifiants documentaires.
- Réexécute P89 sur chaque témoin et compare la dominante P88.

## Statuts
- `SIGNAL_OBSERVE_RARE_DANS_TEMOINS_PLACEBO`
- `SIGNAL_NON_DISTINGUE_DES_TEMOINS_PLACEBO`
- `AUCUNE_DOMINANTE_OBSERVEE`

La valeur empirique est (1 + nombre de témoins avec la même dominante) / (1 + nombre
de témoins). Avec 19 témoins, la résolution minimale est 0,05.

## Limites
Ce témoin synthétique détruit l'ordre des mots mais n'est pas un corpus naturel sans
régularité. Il ne neutralise pas les biais de sélection, de source, de longueur ou
d'annotation. Un signal rare dans ces témoins n'est ni une preuve de vérité ni une
démonstration de compréhension du français.
