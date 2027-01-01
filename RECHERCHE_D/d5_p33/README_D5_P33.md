# D5-P33 — futur simple français actif/passif

## Objectif
Étendre le parseur contrôlé au futur simple pour l'actif et le passif, tout en gardant la temporalité dans la signature P26.

## Formes prises en charge
- Actif : `Le capteur mesurera la pression.`
- Actif pluriel : `Les capteurs mesureront les pressions.`
- Actif négatif : `Le capteur ne mesurera pas la pression.`
- Passif : `La pression sera mesurée par le capteur.`
- Passif pluriel : `Les pressions seront mesurées par les capteurs.`
- Passif négatif : `La pression ne sera pas mesurée par le capteur.`

Les formes verbales restent explicitement déclarées dans le lexique.

## Contrôles
- Le nombre du patient passif doit correspondre à sera/seront.
- Le genre/nombre du participe passif doit correspondre au patient.
- Mode strict : traits manquants -> INDETERMINE; contradiction -> REFUS.
- P23 conserve `temps_grammatical:futur_simple`.
- Actif/passif au futur, mêmes rôles/polarité/prédicat : même signature.
- Présent et futur : signatures distinctes.

## Limites
Futur simple limité aux formes lexicalisées. Pas de futur antérieur, conditionnel, subjonctif, passif sans agent ou propositions multiples. Les lexiques sont manuels et les tests internes, non indépendants.
