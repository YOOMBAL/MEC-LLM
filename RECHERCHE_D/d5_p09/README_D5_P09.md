# D5-P09 — alignement par contexte relationnel typé

P09 enrichit le profil P08 : pour chaque occurrence d'une entité, il enregistre l'arité, la position et les types des autres participants. Les noms de prédicats restent ignorés afin de tester une analogie entre vocabulaires différents.

## Garde-fous
- Une liaison source unique est exigée.
- Les types observés doivent être cohérents avec les types déclarés.
- Chaque entité alignée doit apparaître dans au moins deux occurrences relationnelles admissibles.
- Les voisins doivent présenter des profils de types compatibles.
- Les égalités de score restent AMBIGUE; l'absence de candidat reste INDETERMINE.
- Les propositions passent ensuite par P07/P03; un résultat positif reste CANDIDAT_A_VERIFIER.

## Ce que P09 ne démontre pas
Les prédicats ne sont pas compris et les types voisins ne prouvent pas les fonctions. Une analogie causale fausse peut conserver exactement les mêmes voisinages typés. Le score Jaccard est une mesure de recouvrement, pas une probabilité. L'ontologie et les faits sont fournis; aucun apprentissage autonome de leur sens n'est démontré. Tests internes, non indépendants.
