# D5-P74 — Note expérimentale

Date : 2027-01-01

## Hypothèse technique

Des formes lexicales utilisées dans des environnements locaux comparables peuvent former des groupes distributionnels utiles comme hypothèses de classes. Ces groupes peuvent être proposés sans fournir au système les noms des catégories grammaticales.

## Implémentation

Le module \`induction_classes_distributionnelles.py\` reçoit exclusivement le texte TRAIN et réutilise le tokenizer de surface P63. Il extrait les contextes gauche/droite, compte le support en phrases distinctes, calcule les similarités de Jaccard et forme des classes par liaison complète.

Le choix de liaison complète est important : A proche de B et B proche de C ne suffit pas à fusionner A, B et C si A et C ne se ressemblent pas eux-mêmes. Les profils et les contextes communs restent consultables.

## Contrôles

La suite vérifie notamment le rapprochement contrôlé de « chat » et « chien », le refus d'une fusion fondée sur un seul contexte partagé, le support sur phrases distinctes, l'invariance à l'ordre d'entrée, l'effet nul d'un doublon exact, et la prévention d'une fusion transitive A-B-C.

## Résultats autorisés

Si les tests passent, on peut conclure que le prototype produit de façon reproductible des classes de formes ayant des profils contextuels communs sur les fixtures synthétiques.

On ne peut pas conclure qu'il a découvert les catégories nom/verbe/déterminant, acquis la grammaire du français, compris le sens des mots ou généralisé à un corpus indépendant.

## Prochaine étape scientifique

Comparer les classes obtenues sur TRAIN à des observations séparées et à des contrôles négatifs, sans donner les annotations au moteur. Ensuite seulement, faire annoter les propositions par des évaluateurs indépendants, après gel du modèle et des seuils.
