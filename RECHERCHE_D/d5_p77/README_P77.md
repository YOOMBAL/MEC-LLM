# D5-P77 — Robustesse du transfert sous variations contrôlées

**Statut : banc logiciel multi-conditions ; aucune validation indépendante sur corpus naturel.**

## Objectif

P77 conserve le modèle et les classes apprises par P74 sur un TRAIN unique. Il évalue ensuite ce même modèle gelé sur plusieurs lots TEST indépendants, correspondant à des changements expérimentaux de vocabulaire de contexte, de longueur de phrase et de construction.

Les noms des conditions décrivent les lots ; ils ne sont jamais transmis à l'inducteur.

## Contrôles obligatoires

- Deux conditions TEST au minimum.
- Au moins deux phrases distinctes dans chaque lot.
- Aucune phrase normalisée partagée avec TRAIN.
- Aucune phrase normalisée partagée entre deux conditions TEST.
- Empreinte TRAIN identique pour toutes les conditions.
- Contrôle négatif par permutation de l'ordre des tokens dans chaque lot, hérité de P76.
- Mesures séparées de couverture, transfert, Jaccard, nouveauté lexicale et longueur.

## Mesures par condition

- Nombre de phrases et longueurs minimale, maximale et moyenne.
- Taille du vocabulaire et proportion de formes absentes de TRAIN.
- Nombre de paires de classes apprises, couvertes et transférées.
- Paires non couvertes lorsque l'une des formes manque.
- Taux de transfert et taux du contrôle permuté.
- Empreintes du TRAIN, du TEST et du TEST permuté.

## Exécution

    python -m unittest discover -s RECHERCHE_D/d5_p77 -p "test_*.py" -v

## Interprétation

Le transfert répété à travers les conditions indique que les relations de contexte mesurées résistent aux transformations réellement présentes dans les lots. Une absence de transfert peut aussi révéler une dépendance à certains contextes lexicaux.

La mesure n'identifie pas de catégorie grammaticale. Elle ne prouve ni compréhension, ni sens, ni généralisation au français en général. Les fixtures de test sont artificielles ; une évaluation réelle exige un corpus autorisé, des documents indépendants, des seuils préenregistrés et une annotation indépendante si des conclusions linguistiques sont visées.
