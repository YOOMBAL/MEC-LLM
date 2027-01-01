# D5-P38 — pronom objet élidé « l' »

## Objectif
Étendre le chemin prudent P35 aux formes françaises « Le capteur l'analyse » et « Le moteur l'observe », lorsque l'antécédent est explicitement fourni et sourcé.

## Règle de résolution
Contrairement à « le » et « la », la forme élidée « l' » ne révèle pas le genre. P38 ne choisit donc jamais un antécédent selon le genre seul. Il exige :
- une seule identité d'antécédent de nombre singulier ;
- un genre connu pour construire l'expansion technique attendue par P35 ;
- les surfaces, offsets, identités, types et références de preuve cohérents ;
- un verbe déjà présent dans le lexique contrôlé de P35.

Deux identités singulières possibles donnent AMBIGU, même si leurs genres diffèrent. Un nombre inconnu, un genre inconnu, une absence d'antécédent ou un verbe non reconnu empêchent la résolution.

## Périmètre
Actif simple, pronom objet direct « l' » ou « l’ » immédiatement avant une forme verbale explicitement lexicalisée, au présent, à l'imparfait ou au futur simple via P35. Les pluriels, temps composés, négations, objets indirects, propositions multiples et clitiques complexes restent hors périmètre.

## Conservation
P38 renvoie le type de résultat P35 attendu par P36. La surface du patient, les offsets, l'extrait source et son empreinte SHA-256 sont ceux de la phrase originale. L'expansion interne « le/la + verbe » n'est pas présentée comme la preuve.

## Garde-fous
Le résultat demeure CANDIDAT_A_VALIDER. Aucune écriture E1, aucun label P17 et aucune décision E6 ne sont créés par P38. Les tests sont internes et non indépendants.

## Tests
`python -m unittest discover -s RECHERCHE_D/d5_p38 -p "test_*.py" -v`
