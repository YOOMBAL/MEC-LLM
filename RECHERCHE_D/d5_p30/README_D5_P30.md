# D5-P30 — reconnaissance du passif au passé composé

## Objectif
Étendre P22 au passif français au passé composé avec complément d'agent explicite.

## Constructions reconnues
- Singulier : `La pression a été mesurée par le capteur.`
- Pluriel : `Les pressions ont été mesurées par les capteurs.`
- Négation : `La pression n'a pas été mesurée par le capteur.`

Les formes participiales restent explicitement lexicalisées. Le parseur n'invente pas les formes du verbe.

## Accord
Le nombre de l'auxiliaire avoir (a/ont) est comparé au nombre du patient, car le patient est le sujet grammatical de la construction passive. Le genre et le nombre du participe sont comparés aux traits lexicaux du patient. En mode strict, les informations manquantes donnent INDETERMINE; un conflit observable donne REFUS.

## Temporalité et signature P26
P22 expose `temps_grammatical=passe_compose`; P23 conserve cette information dans le contexte P17. La signature canonique P26 est versionnée en schéma 2 et intègre maintenant le temps grammatical. Ainsi, un passif présent et le même passif au passé composé ne sont pas confondus, même si la structure agent/patient est identique. L'invariance actif/passif reste applicable à temps égal.

## Limites
Passif limité à est/sont au présent et a/ont été au passé composé, avec agent exprimé. Pas de plus-que-parfait, futur antérieur, passif sans agent, formes pronominales ou constructions complexes. Les lexiques restent manuels. Tests internes, non indépendants.

## Tests
python -m unittest discover -s RECHERCHE_D/d5_p30 -p "test_*.py" -v
