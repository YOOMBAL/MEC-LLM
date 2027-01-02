# D5-P67 — Comparaison contrôlée des mécanismes de surface

**Statut : protocole comparatif expérimental ; aucune découverte grammaticale ou sémantique revendiquée.**

## Question
Les cadres positionnels P63 et les motifs lexicaux P66 apportent-ils une capacité de détection supérieure à des prédictions triviales sur les mêmes contrôles ?

## Procédure
1. P63 et P66 reçoivent exactement le même TRAIN brut.
2. Les deux mécanismes sont induits avant toute lecture des contrôles.
3. Les contrôles possèdent des étiquettes de protocole « signature_presente » ou « signature_absente ».
4. On compare les deux méthodes à des prédictions constantes : toujours positive et toujours négative.
5. Une baseline majoritaire calculée sur les étiquettes de contrôle est incluse uniquement comme oracle diagnostique. Elle ne constitue pas une baseline déployable et ne doit pas être utilisée pour prétendre à une généralisation.

## Mesures
Exactitude, précision, rappel, F1, vrais/faux positifs et vrais/faux négatifs. Les mêmes contrôles sont utilisés pour toutes les méthodes.

## Précaution sur les étiquettes
Les étiquettes sont définies par les perturbations du protocole : présence ou absence de signatures de surface. Elles ne signifient pas qu'une phrase est grammaticalement correcte ou incorrecte. Une phrase naturelle peut être classée négative si elle ne porte pas les signatures apprises.

## Limites
Le corpus est petit, artificiel et écrit par les concepteurs du système. Les méthodes partagent le même tokenizer P63. Les contrôles ne sont pas indépendants ni validés à l'aveugle. Les résultats mesurent la conformité au banc, pas la compréhension du français.

## Étape suivante P68
Créer un corpus de phrases naturelles plus varié, faire produire les annotations de contrôle par une personne indépendante, préenregistrer les critères, séparer TRAIN/DEV/TEST et mesurer les résultats sans ajuster les seuils après consultation du TEST.
