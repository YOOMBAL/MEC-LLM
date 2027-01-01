# D5-P25 — reconnaissance prudente de la voix passive française

## Extension apportée
P25 étend le micro-parseur P22 avec une seconde structure, définie uniquement par le lexique verbal :

- actif : `Le capteur mesure la pression.`
- passif avec agent exprimé : `La pression est mesurée par le capteur.`
- passif négatif : `La pression n'est pas mesurée par le capteur.`

La forme participiale, son lemme, son prédicat et sa valence passive doivent être explicitement déclarés dans le lexique. Le parseur n'invente ni participes ni conjugaisons.

## Normalisation des rôles
Même si l'ordre syntaxique change, la sortie conserve un ordre sémantique conventionnel :
- agent = groupe introduit par `par`;
- patient = groupe nominal placé avant l'auxiliaire `être`.

La propriété `voix` conserve `active` ou `passive`. P23 propage aussi la voix dans le contexte de l'observation P17. Cela permet de comparer les deux formulations sans perdre leur forme grammaticale.

## Abstentions et refus
- agent passif non exprimé : INDETERMINE;
- agent absent du lexique : INDETERMINE;
- agent ambigu : AMBIGU;
- identifiant unique des deux côtés : REFUS;
- forme participiale non répertoriée : INDETERMINE.

Aucun rôle agent n'est inventé lorsqu'il manque.

## Limites connues
- Passif limité à `est/sont + participe + par`, ou à la forme négative `n'est/n'est pas + participe + par`.
- Pas de passif sans complément d'agent dans ce prototype.
- L'accord en genre et en nombre n'est pas vérifié, car le lexique courant ne porte pas encore ces traits.
- Pas de formes composées comme `a été mesuré`, passif pronominal ou constructions participiales complexes.
- La correction grammaticale ne prouve pas la vérité de la relation.
- Toute extraction reste un candidat à validation humaine.

## Tests
`python -m unittest discover -s RECHERCHE_D/d5_p25 -p "test_*.py" -v`

Tests internes, non indépendants.
