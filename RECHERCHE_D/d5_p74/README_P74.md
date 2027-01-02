# D5-P74 — Induction de classes distributionnelles candidates

**Statut : prototype d'induction non supervisée sur texte brut ; aucune catégorie grammaticale validée.**

## Objectif

P68 proposait des paires de formes proches selon leurs voisins immédiats. P74 franchit une étape : il rassemble prudemment des formes partageant plusieurs contextes gauche/droite et construit des classes candidates. Il ne reçoit que des phrases TRAIN en texte brut.

## Entrées interdites à l'inducteur

- Étiquettes de catégories grammaticales (nom, verbe, déterminant, etc.).
- POS tags, arbres syntaxiques ou analyses P22.
- Lexique grammatical de référence.
- Paires annotées, sens attendus ou classes cibles.
- Phrases TEST.

## Méthode

1. Tokenisation par le tokenizer de surface P63.
2. Déduplication des phrases tokenisées : répéter une phrase ne doit pas augmenter artificiellement le support.
3. Construction, pour chaque forme, d'un profil d'environnements gauche/droite observés. Les limites de phrase sont explicites.
4. Calcul de la similarité de Jaccard entre profils.
5. Filtrage par support en phrases distinctes, nombre minimal de contextes communs et seuil de similarité.
6. Regroupement hiérarchique à liaison complète : chaque paire à l'intérieur d'une classe doit satisfaire les seuils. Cela limite les fusions par simple chaîne de ressemblances.
7. Conservation des profils, contextes communs, supports et empreintes pour audit.

## Exécution locale

Depuis la racine du dépôt :

    python -m unittest discover -s RECHERCHE_D/d5_p74 -p "test_*.py" -v

Exemple d'utilisation après avoir ajouté le dossier P74 au PYTHONPATH :

    from induction_classes_distributionnelles import induire_classes_distributionnelles

    resultat = induire_classes_distributionnelles(phrases_train)
    print(resultat.vers_dict())

## Interprétation

Une classe candidate signifie uniquement que les formes présentent des environnements locaux proches dans ce corpus TRAIN. Elle ne signifie pas que les formes ont le même sens, la même catégorie grammaticale, le même rôle syntaxique ou qu'elles sont interchangeables dans toutes les phrases.

Les seuils sont des paramètres expérimentaux et doivent être préenregistrés pour une évaluation indépendante. La liaison complète réduit les fusions transitives abusives, mais ne supprime pas les biais du corpus ni les ambiguïtés de contexte.

## Tests et limites

Les tests utilisent de petits corpus artificiels conçus pour vérifier les comportements logiciels : reproductibilité, support sur phrases distinctes, refus des seuils invalides, contrôle de faux rapprochements simples et prévention de chaînes A-B-C. Ils ne valident pas une découverte linguistique sur le français naturel.

Aucun corpus externe n'est téléchargé, aucun jeu TEST n'est exploité et aucune performance linguistique générale n'est revendiquée.
