# D5-P59 — Contrôles négatifs et baselines minimales

**Statut : infrastructure de mesure testée sur données synthétiques ; aucune découverte linguistique revendiquée.**

## Question

Éviter qu'un système paraisse performant parce qu'on ne rapporte que son exactitude sur les cas traités, ou parce qu'on omet une baseline triviale. Distinguer explicitement :

- exactitude globale (les abstentions comptent comme non-réussites) ;
- couverture (part des cas sur lesquels le système répond) ;
- exactitude sélective (exactitude parmi les réponses émises) ;
- erreurs et abstentions.

## Ajouts P59

- Baseline majoritaire construite uniquement à partir des labels TRAIN ; égalités résolues de façon déterministe.
- Permutation reproductible des labels, conservant exactement leur distribution, pour fabriquer un contrôle négatif.
- Mesure commune des prédictions, avec abstention représentée par `None`.
- Refus des entrées vides, des longueurs incompatibles et des paramètres de permutation invalides.

## Ce que cela permet

Ces fonctions empêchent certaines présentations trompeuses des résultats et facilitent des comparaisons équitables lorsque tous les systèmes reçoivent les mêmes cas. Un contrôle à labels permutés permet de vérifier si un pipeline semble réussir même lorsque l'association entre exemples et labels est détruite.

## Ce que cela ne permet pas

- La permutation n'est pas, à elle seule, un test statistique ni une preuve d'absence de fuite.
- La baseline majoritaire n'est pas une baseline linguistique complète.
- Les tests fournis sont écrits par les auteurs du projet et restent internes.
- Aucun corpus indépendant, annotateur externe, résultat sur VAL aveugle ou apprentissage autonome du français n'est fourni.
- Le contrôle doit être appliqué au pipeline complet, avec partitionnement fixé avant calcul ; permuter uniquement les labels après avoir consulté les résultats ne suffit pas.

## Prochaine expérience

Brancher ces métriques à un même protocole d'évaluation TRAIN/DEV pour B0 (abstention), baseline majoritaire, B1/B2 et MEC-LLM. Ajouter ensuite une expérience à labels permutés exécutée de bout en bout et un jeu de contre-exemples structurels créé indépendamment. Toute validation générale attend toujours un dépositaire VAL réellement indépendant.
