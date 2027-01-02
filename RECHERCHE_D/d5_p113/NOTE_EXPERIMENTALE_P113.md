# NOTE EXPÉRIMENTALE P113 — Incertitude statistique

Statut : analyse statistique descriptive implémentée ; aucune expérience
linguistique indépendante ni découverte revendiquée.

P113 réutilise les métriques P111 et ajoute des intervalles de Wilson à 95 %
pour couverture, exactitude globale et exactitude conditionnelle aux
prédictions émises. Il calcule des comparaisons appariées de la justesse de
deux systèmes avec le test exact bilatéral de McNemar.

Les abstentions sont considérées comme non correctes dans le calcul apparié.
Le test ne mesure que la différence de décisions sur cet échantillon. Aucune
correction des comparaisons multiples n'est appliquée. Les intervalles
binomiaux supposent une structure d'échantillonnage qui peut être violée si
plusieurs phrases proviennent du même document.

Les tests sont synthétiques. Les mesures ne prouvent ni généralisation
grammaticale, ni compréhension, ni indépendance des données.
