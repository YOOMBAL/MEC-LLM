# D5-P65 — Traitement segmenté des corpus de longueurs différentes

**Statut : extension technique du cadre P63 ; pas une découverte de grammaire française.**

## Problème
P63 refuse un TRAIN contenant des phrases de longueurs tokenisées différentes. Mélanger ces phrases dans un tableau positionnel unique serait incorrect : une même position numérique ne représente pas nécessairement le même contexte dans des phrases de longueurs différentes.

## Solution
P65 partitionne le TRAIN par longueur tokenisée et induit un modèle P63 distinct pour chaque groupe. Il n'effectue ni remplissage, ni troncature, ni alignement artificiel. Un groupe avec moins de deux phrases reste explicitement marqué `DONNEES_INSUFFISANTES`.

Chaque contrôle est envoyé uniquement au modèle de sa longueur. Si aucun modèle suffisamment alimenté n'existe pour cette longueur, le système répond `LONGUEUR_NON_APPRISE` au lieu d'extrapoler.

## Ce que cela apporte
Le système peut traiter un corpus hétérogène sans mélanger les positions de structures de tailles différentes. Les limites de couverture sont visibles et les groupes insuffisants ne sont pas transformés en modèles artificiels.

## Limites
Les modèles par longueur restent des modèles de surface simples. Les phrases de même longueur peuvent avoir des structures différentes ; les segmenter par nombre de mots ne résout ni l'ambiguïté, ni la syntaxe, ni la sémantique. Les petits groupes produisent peu ou pas d'ancrages.

## Suite
P66 devra étudier des représentations positionnelles plus souples (séquences, sous-séquences et fenêtres locales) et comparer leur robustesse à une baseline sans apprentissage, sans injecter de catégories grammaticales.
