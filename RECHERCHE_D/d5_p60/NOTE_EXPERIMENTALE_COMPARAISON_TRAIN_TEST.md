# D5-P60 — Comparaison contrôlée TRAIN/TEST

**Statut : expérience synthétique reproductible ; aucune validation indépendante ni découverte générale.**

## Hypothèse testée

Une règle simple peut-elle être induite sur des combinaisons observées pendant TRAIN puis appliquée à une combinaison de caractéristiques non vue pendant l'apprentissage ?

## Protocole

- TRAIN et TEST sont transmis séparément à l'outil.
- Seul TRAIN est envoyé à l'inducteur P57.
- Trois systèmes sont comparés sur les mêmes exemples TEST :
  1. prédiction constante par classe majoritaire de TRAIN ;
  2. règles symboliques induites depuis TRAIN ;
  3. même induction après permutation reproductible des labels TRAIN.
- Les abstentions sont comptées comme non-réussites dans l'exactitude globale et mesurées séparément.
- TEST n'est jamais réutilisé pour apprendre, régler les seuils ou sélectionner les règles.

## Micro-expérience synthétique

TRAIN contient quatre combinaisons couleur/forme :
- rouge+cercle et rouge+carré → A ;
- bleu+cercle et bleu+carré → B.

TEST contient deux combinaisons avec une forme absente de TRAIN :
- rouge+triangle → A ;
- bleu+triangle → B.

Avec une recherche limitée à une condition et une précision minimale de 1, le moteur peut induire couleur=rouge → A et couleur=bleu → B. La baseline majoritaire choisit A en cas d'égalité résolue lexicalement. Le test automatisé vérifie ce transfert sur la forme inédite.

## Interprétation autorisée

Si le test passe, il montre que l'inducteur P57 sait retrouver une régularité de couleur à partir de données structurées, et l'appliquer à une nouvelle combinaison de forme dans ce minuscule jeu synthétique. C'est un exemple de généralisation combinatoire locale.

## Interprétations interdites

Ce résultat ne prouve pas :
- que MEC-LLM extrait spontanément couleur, forme ou rôles d'une phrase ;
- qu'il apprend le français sans grammaire ou lexique codés ;
- qu'il comprend la causalité ou les concepts ;
- qu'il généralise à des domaines inconnus ;
- qu'il réussit un test indépendant aveugle.

Le contrôle permuté utilise une seule permutation déterministe : il sert de diagnostic de pipeline, pas de test statistique. Une étude robuste devra répéter les permutations, préenregistrer le protocole, utiliser plusieurs domaines, des partitions lexicales et structurelles, et un jeu aveugle détenu par un tiers.

## Prochaine étape

Ajouter plusieurs graines et domaines synthétiques, puis comparer la performance moyenne et la dispersion. Ensuite, remplacer les features artificielles par des annotations linguistiques créées indépendamment du parseur P22. Le corpus externe reste indispensable pour toute affirmation de généralisation réelle.
