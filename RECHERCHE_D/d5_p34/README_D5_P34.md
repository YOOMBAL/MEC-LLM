# D5-P34 — banc transversal des temps et des voix

## Objectif
Mesurer la cohérence de P22/P26 sur quatre temps déjà pris en charge :
présent, imparfait, passé composé et futur simple, en comparant les formes actives et passives.

## Couverture
22 cas :
- 4 invariances actif/passif à temps égal;
- 5 différences temporelles attendues;
- 7 différences dues à la négation, l'inversion agent/patient, au prédicat, à l'identité ou au type;
- 6 refus/abstentions pour accord, entité inconnue, verbe inconnu, agent absent ou ambiguïté.

## Critère central
La signature conserve le prédicat, la polarité, les identités/types de rôle et le temps grammatical. La voix et la surface sont ignorées. Un actif et un passif à temps égal peuvent donc partager une signature; deux temps différents ne le peuvent pas.

## Qualification
Banc interne conçu par le développeur, non indépendant. Il mesure les invariants explicitement encodés et ne constitue pas une évaluation indépendante de compréhension libre du français.

## Exécution
python RECHERCHE_D/d5_p34/banc_temps_grammaticaux_p34.py

## Tests
python -m unittest discover -s RECHERCHE_D/d5_p34 -p "test_*.py" -v
