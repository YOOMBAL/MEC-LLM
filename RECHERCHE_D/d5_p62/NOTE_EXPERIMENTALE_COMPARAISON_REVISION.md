# D5-P62 — Comparaison des stratégies de révision

**Statut : expérimentation synthétique, non indépendante et non linguistique.**

## Question expérimentale
Après qu'un contre-exemple a contredit une règle, quelle politique est la moins risquée : rejeter strictement la règle, la conserver en signalant le risque, ou réinduire des règles à partir de TRAIN augmenté du lot REVISION ?

## Séparation des données
- TRAIN : induit les règles initiales.
- REVISION : audite les règles et est ajouté à l'apprentissage uniquement pour la stratégie de réinduction.
- TEST : reste hors de la construction des trois stratégies ; il sert uniquement à comparer leurs résultats.

## Mesures
Le rapport donne exactitude sur prédictions, couverture, erreurs, abstentions et coût pondéré. Les coûts d'une fausse affirmation et d'une abstention sont paramétrables ; ils doivent être fixés avant une expérience réelle, pas ajustés après lecture des résultats.

## Trois politiques
1. `rejet_strict_et_abstention` : retire les règles contredites.
2. `maintien_signale_non_recommande` : conserve les règles initiales, mais leur maintien est explicitement signalé comme politique risquée.
3. `reinduction_train_plus_revision` : apprend de nouveau sur TRAIN + REVISION, sans utiliser TEST.

## Limites
Les caractéristiques et labels sont fournis structurés par l'expérimentateur. Aucun texte français brut n'est compris ni transformé en caractéristiques. Les résultats sur un petit jeu synthétique ne prouvent ni intelligence générale, ni acquisition autonome, ni découverte scientifique. Une seule partition TEST synthétique n'est pas une validation aveugle indépendante.
