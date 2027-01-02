# NOTE EXPÉRIMENTALE P119 — Statistiques appariées M/A

**Statut :** analyse statistique implémentée ; aucune VAL indépendante.

P119 reçoit le rapport dimensionnel P117, après production et scellement des
prédictions M et A. Il calcule des intervalles de Wilson pour les performances
globales et par dimension, puis les tests exacts bilatéraux de McNemar sur les
cas discordants.

La comparaison stricte utilise `case_correct` P117. Les comparaisons
D1-D7 utilisent `dimensions[dimension].ok` et ne conservent que les cas où
la dimension est applicable dans les deux systèmes. Les statistiques sont
orientées explicitement M moins A. Une correction de Holm-Bonferroni est
appliquée à la famille des tests stricte et dimensionnels disponibles.

Les intervalles supposent des unités d'observation suffisamment indépendantes.
Les dépendances entre phrases d'un document ne sont pas modélisées ; aucun
ajustement par source/document ou bootstrap en grappes n'est fait. Les tests
synthétiques CI vérifient le calcul, pas la validité d'un résultat scientifique.

Une valeur p ajustée ne prouve pas que l'ablation cause une différence sur
d'autres textes, ni que le moteur généralise le français. Une VAL indépendante,
scellée et annotée par des tiers reste nécessaire.
