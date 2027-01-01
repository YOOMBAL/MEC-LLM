# D5-P32 — voix active et passive à l'imparfait

## Objectif
Étendre l'analyse du français contrôlé à l'imparfait, pour comparer des formulations actives et passives au même temps.

## Constructions prises en charge
- Actif : `Le capteur mesurait la pression.`
- Actif pluriel : `Les capteurs mesuraient les pressions.`
- Passif : `La pression était mesurée par le capteur.`
- Passif pluriel : `Les pressions étaient mesurées par les capteurs.`
- Négation passive simple : `La pression n'était pas mesurée par le capteur.`

Les formes actives de l'imparfait et les participes passifs doivent être explicitement présents dans le lexique. Les formes verbales gardent leurs accents.

## Accord et abstention
- Le patient passif est comparé à était/étaient et au genre/nombre du participe.
- Un conflit observable donne REFUS.
- Le mode strict exige les traits du lexique; sinon INDETERMINE.
- L'actif vérifie le nombre du sujet au regard de la forme verbale explicitement lexicalisée; il ne devine pas les conjugaisons.

## Signature
P26 conserve le temps grammatical. Les formes actives et passives de l'imparfait ont la même signature si les participants, prédicat, type et polarité sont identiques. Présent et imparfait restent distincts.

## Limites
Grammaire limitée au présent actif/passif, à l'imparfait actif/passif, et au passé composé P30/P31. Pas de plus-que-parfait, futur, conditionnel, subjonctif, passif sans agent, relatives ou constructions complexes. Les tests sont internes et non indépendants.

## Tests
python -m unittest discover -s RECHERCHE_D/d5_p32 -p "test_*.py" -v
