# D5-P26 — signature canonique, invariants et temporalité

## Objectif
Mesurer précisément quelles différences de surface ne changent pas la structure relationnelle, et quelles différences doivent absolument changer la signature.

## Informations conservées
- prédicat lexical contrôlé;
- polarité positive/négative;
- temps grammatical explicite (présent / passé composé dans les formes prises en charge);
- identité et type de l'agent;
- identité et type du patient.

## Informations volontairement exclues
- ordre syntaxique actif/passif;
- voix grammaticale;
- surface textuelle et casse;
- ponctuation;
- offsets des arguments;
- ordre matériel des arguments dans la structure d'origine.

Les rôles sont triés selon l'ordre canonique agent/patient avant de calculer le JSON canonique et son SHA-256.

## Invariants attendus
- « Le capteur mesure la pression » et « La pression est mesurée par le capteur » donnent la même signature si les identités, types, prédicat, polarité et temps grammatical sont identiques.
- Une négation, un temps différent, un prédicat différent, un agent/patient inversé ou un type différent produisent une signature différente.
- Un résultat AMBIGU ou INDETERMINE ne peut pas être signé.

## Interprétation
Une même signature établit seulement une identité structurelle sous le lexique fourni. Elle ne prouve pas une équivalence vraie, une causalité, une loi physique ou la véracité d'une phrase.

## Tests
python -m unittest discover -s RECHERCHE_D/d5_p26 -p "test_*.py" -v

Tests internes, non indépendants.


Le schéma a été versionné en `MEC-LLM/D5-P26/SIGNATURE_RELATION/2` afin d'ajouter le temps grammatical aux dimensions conservées. La voix et la surface restent exclues; le temps, lui, change les conditions temporelles de la proposition.
