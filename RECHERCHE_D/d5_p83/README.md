# D5-P83 — Construction de concepts candidats

P83 transforme les classes distributionnelles candidates de P74 en objets
conceptuels provisoires. Chaque objet conserve ses formes, les preuves de
similarité paire par paire, l'empreinte d'entraînement et un identifiant
déterministe.

## Principe scientifique
Le moteur ne donne aucun sens aux formes. « chat » et « chien » peuvent être
regroupés comme formes ayant des profils contextuels proches ; P83 ne conclut
pas qu'elles désignent des animaux, qu'elles sont des noms, ni qu'elles ont
une signification identique. L'interprétation reste `null`.

## Vérifications
- Chaque classe doit contenir au moins deux formes présentes dans les profils.
- Chaque paire interne attendue doit disposer d'une preuve.
- Une forme ne peut appartenir à deux classes dans le même rapport.
- Les scores doivent être compris entre 0 et 1.
- L'identifiant est dérivé de l'empreinte TRAIN, des formes et des preuves.

## Limites
Les classes d'entrée restent des hypothèses P74. P83 n'ajoute pas de vérité
sémantique et n'est pas une validation indépendante. La prochaine étape devra
tester la persistance, la révision, les contre-exemples et l'évaluation humaine
sans transformer automatiquement une hypothèse en connaissance validée.
