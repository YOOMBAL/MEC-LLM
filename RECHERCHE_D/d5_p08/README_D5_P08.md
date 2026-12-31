# D5-P08 — alignement structurel automatique, prudent

P08 propose des correspondances source-cible sans demander leurs noms à l'opérateur. Il compare des profils relationnels composés du nombre d'arguments et de la position de chaque entité. Les noms des prédicats sont ignorés afin de permettre un premier test de transfert entre vocabulaires différents.

## Contrat
- Les prémisses source doivent avoir une unification unique, avec types compatibles selon P06.
- Les cibles sont recherchées uniquement parmi les entités observées dans des faits cibles sourcés et au statut hypothèse/validée.
- La compatibilité de type est obligatoire.
- Le score est une similarité de Jaccard sur les occurrences (arité, position); ce n'est ni une probabilité ni une mesure de vérité.
- Une égalité au meilleur score produit AMBIGUE; aucun choix arbitraire.
- L'absence de candidat structurel suffisant produit INDETERMINE.
- Les correspondances proposées sont ensuite soumises à P07. Les préconditions, exceptions et contre-exemples restent contrôlés par P03.
- Tout succès reste CANDIDAT_A_VERIFIER.

## Limites scientifiques
P08 ne comprend pas le sens des prédicats, ne découvre pas les fonctions causales, ne prouve pas qu'une position relationnelle équivaut à un rôle, et n'apprend pas l'ontologie. Un score structurel identique peut masquer des rôles sémantiquement différents. Les tests sont internes, fabriqués avec le développement, et non une évaluation indépendante. Aucune découverte générale n'est revendiquée.
