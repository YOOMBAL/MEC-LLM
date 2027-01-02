# NOTE EXPÉRIMENTALE P120 — Incertitude par grappes documentaires

**Statut :** bootstrap cluster implémenté ; aucune estimation réelle si la
provenance documentaire n'est pas fournie.

P120 répond à une limite explicite de P113/P119 : leurs intervalles binomiaux
et tests appariés traitent les cas comme des unités sans modéliser la
dépendance de phrases issues d'un même document. P120 rééchantillonne les
identifiants de documents avec remise et inclut toutes les phrases d'un
document sélectionné dans chaque réplication.

Les intervalles percentiles 95 % sont calculés pour les exactitudes strictes
M/A, leur différence M-A et les dimensions D1-D7 lorsque les cas sont
applicables. La graine est explicite et les tirages sont reproductibles.

La fonction n'infère jamais les documents à partir des phrases. Sans mapping
complet et au moins deux identifiants documentaires, elle renvoie
NON_ESTIMABLE. Deux documents seulement restent une base extrêmement faible ;
le résultat est un outil d'analyse, pas une validation scientifique.

Aucun corpus de tiers ni VAL indépendant n'est intégré. La provenance,
l'indépendance des sources et la représentativité du corpus doivent être
contrôlées séparément.
