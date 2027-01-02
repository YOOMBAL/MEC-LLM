# D5-P78 — Note expérimentale

Date : 2027-01-01

## Hypothèse

Une classe candidate peut contenir une forme dont les contextes observés sont très dispersés. Avant d'interpréter la classe, un audit de diversité contextuelle peut aider à repérer les formes qui exigent une inspection séparée.

## Méthode

P78 reprend les phrases TRAIN distinctes après tokenisation P63, calcule pour chaque forme les contextes immédiats directionnels et leurs fréquences, puis l'entropie normalisée de cette distribution.

Les formes dont le support en phrases, le nombre d'occurrences ou le nombre de contextes sont insuffisants restent explicitement indéterminées. Les autres peuvent recevoir un signal de diversité élevée selon un seuil configurable.

## Non-interférence

P78 appelle P74 pour obtenir les classes candidates, mais n'en modifie aucune. Les classes originales et leur empreinte sont conservées. Les alertes sont des annotations de prudence, pas des décisions de rejet ou de promotion.

## Portée

La fixture « avocat » mélange volontairement des contextes de plusieurs usages possibles. Le moteur ne reçoit pas ces catégories d'usage et P78 ne conclut pas qu'il a identifié des sens. Les résultats montrent uniquement que le calcul de diversité contextuelle fonctionne sur cette fixture synthétique.
