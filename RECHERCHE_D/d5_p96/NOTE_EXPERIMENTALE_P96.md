# D5-P96 — Fenêtres contextuelles pondérées depuis du français brut

Date : 2027-01-01  
Statut : prototype exploratoire ; aucune découverte linguistique validée.

## Question technique

Peut-on dépasser les seuls voisins immédiats P68/P74 et construire, sans annotations, des profils contextuels directionnels à plusieurs distances, en réduisant le poids des contextes partagés par presque toutes les formes ?

## Méthode

- Entrée de l'inducteur : phrases TRAIN brutes uniquement.
- Tokenisation et normalisation reprises de P63 ; aucune liste de mots-outils, POS, catégorie, lexique, parseur, annotation ou règle cible.
- Pour chaque forme, extraction des contextes gauche/droite jusqu'à un rayon configurable (1 à 5).
- Support compté en phrases tokenisées distinctes ; les doublons exacts sont neutralisés.
- Pondération IDF calculée sur les profils observés dans le seul TRAIN.
- Similarité cosinus sur vecteurs binaires pondérés ; propositions filtrées par support et nombre de contextes communs.
- Sorties limitées à des paires candidates, avec scores, contextes communs, supports et empreinte du TRAIN.

## Ce que P96 ajoute

P68/P74 utilisent des voisins immédiats et une similarité Jaccard. P96 conserve la direction et la distance des contextes, observe jusqu'à cinq positions de chaque côté et pondère les contextes très répandus. Cela permet de tester si des formes restent proches au-delà d'un seul voisin immédiat.

## Garde-fous

P96 n'accepte aucun attendu, label, phrase TEST ou nom de catégorie grammaticale. Il ne promeut pas de paires en classes validées. Les paramètres sont visibles et doivent être gelés avant toute évaluation indépendante. Les textes sources ne sont pas recopiés dans les rapports ; seule une empreinte est produite.

## Résultats autorisés

Les tests synthétiques peuvent vérifier la reproductibilité, l'effet du rayon, la déduplication, les seuils et la traçabilité des contextes. Ils ne démontrent pas que les paires sont grammaticalement correctes, sémantiquement proches ou utiles sur du français naturel.

## Limites et prochaine expérience

Le tokenizer P63 est rudimentaire ; la fenêtre locale reste sensible à l'ordre des mots, à la morphologie, aux mots fréquents et à la taille du corpus. L'IDF est une pondération statistique, pas une compréhension. La prochaine étape valable exige un corpus français externe dont la licence est compatible avec l'usage prévu, une séparation par document, des paramètres préenregistrés et une annotation humaine indépendante. Aucun corpus tiers n'est téléchargé ou intégré par cette étape.
