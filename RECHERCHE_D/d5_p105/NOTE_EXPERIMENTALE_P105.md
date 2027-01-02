# D5-P105 — Révision épistémique traçable

## Question
Comment relier les hypothèses issues des modules D5 aux observations de validation sans mélanger les partitions, effacer les contre-exemples ou transformer un score en vérité ?

## Fonctionnement
P105 reçoit une hypothèse et des observations individualisées. Chaque observation porte un identifiant, l'identifiant du candidat, sa partition (TRAIN, VALIDATION ou TEST), une forme, la présence de l'antécédent et du conséquent, un groupe de source et une référence de preuve.

- TRAIN est exclu des diagnostics externes.
- Les observations sans antécédent sont hors champ et exclues du diagnostic de la règle conditionnelle.
- VALIDATION et TEST sont diagnostiqués séparément par P104.
- Un contre-exemple demeure une preuve CONTRE ; il n'est pas effacé par les témoins.
- Les hypothèses restent des hypothèses, même si plusieurs groupes de source déclarés les soutiennent.

## Historique
`enregistrer_revision` ajoute une décision humaine déclarée à une nouvelle version de l'historique. Les événements antérieurs sont copiés et conservés. Une chaîne d'empreintes SHA-256 détecte les altérations accidentelles ou non coordonnées. Elle n'authentifie ni l'auteur, ni la source, ni la vérité de la décision.

## Garde-fous
P105 ne modifie aucune règle P101/P102, ne réinduit pas de candidat, ne réutilise pas TEST pour apprendre, ne fusionne pas VALIDATION et TEST et ne promeut rien automatiquement. Les groupes de source et déclarations d'indépendance restent des métadonnées fournies, non vérifiées.

## Validation
Tests unitaires synthétiques couvrant le cloisonnement, les contradictions, les références croisées entre partitions, l'immutabilité des entrées, l'historique append-only et la détection d'altération. Les tests valident l'implémentation, pas une découverte linguistique.

## Limites
Le module suppose que les observations et partitions sont correctement préparées en amont. Il ne vérifie pas l'authenticité des sources, l'indépendance réelle des documents, la qualité des annotations, ni la représentativité du corpus. Aucun résultat de compréhension autonome du français n'est revendiqué.
