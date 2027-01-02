# D5-P79 — Note expérimentale

Date : 2027-01-01

## Question

Les paires de formes réunies dans les classes P74 sont-elles dépendantes d'une phrase particulière du TRAIN ?

## Méthode

P79 induit les classes sur le TRAIN complet, puis exécute une série de réinductions après retrait individuel de chaque phrase distincte. Les ensembles de paires sont comparés par Jaccard. Les paires perdues et nouvellement apparues sont conservées pour chaque retrait.

Les sorties ne conservent pas les phrases retirées ; elles conservent leur empreinte SHA-256, les résultats de comparaison et les paramètres.

## Portée

Le retrait unitaire mesure la sensibilité aux exemples du TRAIN. Les sous-échantillons restent dépendants et se recouvrent fortement. Une bonne rétention ne prouve ni généralisation à de nouveaux documents, ni justesse de catégories grammaticales, ni compréhension du français.
