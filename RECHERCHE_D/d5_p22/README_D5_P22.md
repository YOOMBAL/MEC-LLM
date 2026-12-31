# D5-P22 — micro-parseur français prudent

## Objectif
Réduire la saisie manuelle des propositions relationnelles, en extrayant une structure limitée depuis une phrase française simple, sans attribuer au moteur une compréhension générale qu'il n'a pas démontrée.

## Grammaire actuellement reconnue
- Une seule phrase par appel.
- Forme active transitive : déterminant + groupe nominal connu + verbe explicitement lexicalisé + déterminant + groupe nominal connu.
- Négation explicite simple : ne ... pas / ne ... point.
- Le sujet devient le rôle agent et l'objet le rôle patient uniquement pour cette grammaire.
- Les identités et types sont fournis par un lexique contrôlé; aucune entité n'est inventée.
- Les verbes doivent être explicitement listés; aucun synonyme n'est ajouté automatiquement.
- Plusieurs lectures, plusieurs verbes reconnus ou un lexique ambigu provoquent une abstention/ambiguïté.

## Sortie
Le résultat `CANDIDAT_A_VALIDER` conserve la relation proposée, la polarité, les types, les offsets exacts des groupes nominaux et le fragment source. Il n'est pas inséré automatiquement dans C12, E1 ou P17. Une validation humaine et des preuves restent nécessaires.

## Limites
Pas de dépendances syntaxiques générales, lemmatisation, passif, relatives, coordination complexe, coreference, désambiguïsation contextuelle ou analyse ouverte. Les rôles agent/patient sont une convention de la microgrammaire SVO, pas une analyse sémantique universelle. Les tests sont internes et non indépendants.

## Tests
`python -m unittest discover -s RECHERCHE_D/d5_p22 -p "test_*.py" -v`
