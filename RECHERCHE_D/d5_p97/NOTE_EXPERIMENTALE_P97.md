# D5-P97 — Relations candidates par co-occupation de cadres

Date : 2027-01-01  
Statut : prototype expérimental ; aucune relation grammaticale ou sémantique validée.

## Question

Les profils distributionnels P96 donnent une proximité de contextes. P97 examine une autre preuve : deux formes apparaissent-elles dans plusieurs cadres locaux exactement identiques, construits sans annotation ? Les paires ainsi proposées réapparaissent-elles dans un corpus TEST qui n'a pas servi à l'induction ?

## Méthode

1. Tokeniser les phrases brutes avec le tokenizer partagé P63.
2. Pour chaque occurrence, construire un cadre local directionnel autour de la forme masquée.
3. Conserver les cadres vus dans au moins deux phrases distinctes et contenant au moins deux formes.
4. Proposer les paires partageant au moins un nombre configurable de cadres.
5. Calculer un Jaccard de cadres communs pour ordonner les propositions.
6. Évaluer séparément la réapparition de ces paires dans TEST ; aucun texte TEST n'est transmis à l'inducteur et le modèle n'est pas modifié.

## Portée

Une paire signifie uniquement : « ces deux formes ont occupé des cadres locaux identiques dans les observations ». Elle ne prouve ni synonymie, ni identité de sens, ni même une fonction syntaxique commune. Les cadres exacts peuvent être rares et dépendre du rayon choisi.

## Contrôles

Tests de reproductibilité sous permutation/dédoublonnage, de seuils, de transfert sur un jeu TEST séparé et d'absence de mutation du modèle. Les phrases de tests sont artificielles et valident le logiciel, pas une découverte sur le français.

## Étape suivante

Comparer P97 à P96 sur un corpus français réel autorisé, avec partition par document, paramètres gelés, témoins négatifs et annotation indépendante. Le corpus externe reste bloqué tant que la licence et l'usage commercial/recherche ne sont pas clarifiés.
