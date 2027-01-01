# D5-P35 — résolution conservatrice des pronoms objets

## Objectif
Reconnaître des formes simples comme « Le capteur la mesure » en réutilisant un antécédent explicitement présent et sourcé dans le contexte précédent.

## Contrat d'antécédent
L'appelant fournit :
- le texte précédent;
- la surface exacte de chaque mention candidate;
- ses offsets exacts;
- l'identité et le type de l'entité;
- genre et nombre;
- identifiant de preuve et localisateur.

P35 vérifie les offsets, la présence exacte de la mention et sa cohérence avec le lexique contrôlé.

## Résolution
- le -> masculin singulier;
- la -> féminin singulier;
- les -> pluriel.

Une seule identité compatible -> candidat P22 avec l'identité de l'antécédent.
Aucune identité compatible -> INDETERMINE.
Plusieurs identités compatibles -> AMBIGU.
Identité incompatible avec le lexique -> INDETERMINE.
Aucun choix par proximité, probabilité ou intuition.

P35 construit une expansion syntaxique interne afin de réutiliser P22, puis rétablit la phrase, les surfaces et les offsets d'origine dans la proposition. La phrase originale reste le texte source.

## Périmètre
Actif simple au présent, à l'imparfait et au futur simple; pronom objet direct le/la/les immédiatement avant le verbe. La négation, les temps composés, les objets indirects, les propositions multiples et les clitiques complexes sont hors périmètre et donnent INDETERMINE.

## Garde-fous
Le résultat reste CANDIDAT_A_VALIDER. Aucune écriture E1, aucun label P17, aucune décision E6. Les preuves antécédentes sont référencées mais leur vérité n'est pas authentifiée.

## Tests
python -m unittest discover -s RECHERCHE_D/d5_p35 -p "test_*.py" -v

Tests internes, non indépendants.
