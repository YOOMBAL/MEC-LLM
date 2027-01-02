# D5-P70 — Contrôles négatifs et baseline de fréquence

**Statut : comparaison synthétique de méthodes ; les annotations sont des étiquettes de protocole artificielles, pas une vérité linguistique indépendante.**

## Question

Les profils contextuels distinguent-ils mieux certaines paires contrôlées qu'une baseline qui ne regarde que la fréquence d'apparition des mots ?

## Méthode

1. Les profils sont appris depuis les phrases TRAIN et évalués sur les phrases TEST via P69.
2. Une liste de paires annotées est transmise uniquement au scorer, après le calcul des profils.
3. Le système contextuel prédit une paire positive si son Jaccard contextuel TEST dépasse le seuil fixé.
4. La baseline calcule uniquement le rapport entre la fréquence du mot le moins fréquent et celle du plus fréquent dans TEST.
5. Les deux systèmes sont évalués avec exactitude, précision, rappel, F1 et matrice de confusion.

## Contrôles synthétiques

Le mini-corpus construit par les auteurs contient une paire positive de contrôle (« chat », « chien ») et des paires négatives (« femme », « homme » ; « chat », « rapidement »). Les étiquettes sont explicites, mais ne sont jamais utilisées pour construire les profils.

## Portée

Cette expérience permet de vérifier que le score contextuel n'est pas simplement une copie de la fréquence brute sur ce petit dispositif. Elle ne permet pas de conclure que le système découvre des classes linguistiques ou comprend les mots. Les exemples, les annotations et les seuils sont synthétiques et contrôlés par les auteurs.

Une suite crédible exige des paires définies par des annotateurs indépendants, un corpus français externe, des partitions par document et des seuils préenregistrés avant l'ouverture du jeu final.
