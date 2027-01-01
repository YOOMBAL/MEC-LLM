# D5-P31 — reconnaissance de l'actif français au passé composé

## Objectif
Compléter le passif passé composé P30 par une analyse active correspondante, afin de comparer des formulations actives et passives au même temps.

## Formes reconnues
- Actif singulier : `Le capteur a mesuré la pression.`
- Actif pluriel : `Les capteurs ont mesuré les pressions.`
- Actif négatif : `Le capteur n'a pas mesuré la pression.`

La forme participiale active est explicitement fournie avec la valence `actif_passe_compose_agent_patient`. Le lexique n'invente pas de conjugaison.

## Contrôle
- Sujet nominal avant a/ont -> rôle agent.
- Objet nominal après le participe -> rôle patient.
- Le nombre du sujet est comparé à a/ont.
- L'accord du participe avec le patient n'est pas appliqué, car l'objet est postposé dans ces formes actives avec avoir.
- Les rôles restent ordonnés agent/patient dans la sortie.

## Comparaison canonique
P26 inclut désormais le temps grammatical :
- actif passé composé / passif passé composé, mêmes participants, prédicat et polarité : même signature;
- présent / passé composé : signatures distinctes;
- une négation ou une inversion agent/patient continue de changer la signature.

## Limites
Grammaire limitée à l'actif passé composé a/ont + participe + objet postposé, avec négation simple n'a/n'ont pas. Pas de COD antéposé, de pronoms objets, d'auxiliaires autres qu'avoir, ni d'autres temps composés. Tests internes, non indépendants.

## Tests
python -m unittest discover -s RECHERCHE_D/d5_p31 -p "test_*.py" -v
