# D5-P107 — intégration contrôlée des résultats expérimentaux

**Qualification :** mécanisme de mise à jour d'un dossier de preuves, pas moteur de découverte autonome.

## Fonction
P107 rattache chaque observation nouvelle à un plan d'expérience, une hypothèse, une partition et une référence. Il rejette les résultats mal rattachés, les doublons et les références déjà présentes. Les résultats VALIDATION sont ajoutés au dossier, puis rediagnostiqués par P105. Un événement append-only conserve les références ajoutées et les empreintes avant/après.

## Barrière TEST
Un résultat TEST est diagnostiqué dans un dossier temporaire isolé. Il ne rejoint pas les observations conservées, ne modifie pas l'historique et ne peut pas alimenter l'induction. La séparation est imposée par le code, pas seulement par une convention.

## Limites
Les tests sont synthétiques. Les empreintes garantissent la détection de modifications accidentelles ou non coordonnées, pas l'authenticité des sources. Les groupes sources sont déclaratifs. Aucune vérité linguistique, indépendance réelle ou découverte n'est établie. Le protocole exige encore des données autorisées, des annotations indépendantes et une réplication externe.
