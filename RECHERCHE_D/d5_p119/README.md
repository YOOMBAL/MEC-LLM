# D5-P119 — Incertitude statistique de la comparaison M/A

P119 ajoute aux résultats P117 :
- intervalles de Wilson à 95 % pour exactitude stricte, exactitude sémantique,
  couverture et chaque dimension disponible ;
- tests exacts bilatéraux de McNemar pour la justesse stricte et D1-D7 ;
- correction de Holm-Bonferroni sur l'ensemble des comparaisons disponibles.

Entrée : un rapport P117 produit après le scellement des prédictions M/A.
Aucune phrase ou référence brute n'est relue.

Exécution :

    python -m unittest discover -s RECHERCHE_D/d5_p119 -p "test_*.py" -v

Les dimensions sont comparées uniquement sur les cas où elles sont applicables.
L'ordre du contraste est toujours M moins A. Les abstentions attendues comptent
comme décisions correctes dans le score strict ; les fausses abstentions sont
des erreurs comme défini par P117.

Les IC et p-values restent descriptifs. Ils ne corrigent pas la dépendance des
phrases issues d'un même document et ne prouvent aucune généralisation externe.
