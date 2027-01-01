# D5-P45 — pronoms indirects « lui / leur »

## Objectif
Résoudre des clitiques datifs dans des constructions contrôlées comme « Le technicien lui parle » et « Le capteur leur répond ».

## Contrat linguistique
- `lui` -> destinataire singulier, quel que soit son genre.
- `leur` -> destinataire pluriel, quel que soit son genre.
- Les antécédents doivent être explicitement mentionnés, exactement localisés, sourcés et présents dans le lexique.
- Plusieurs destinataires compatibles ou nombre inconnu provoquent l'abstention.
- Le verbe et l'accord du sujet sont déclarés dans un lexique dative propre à P45.

## Structure
Le résultat expose deux rôles : `agent` et `destinataire`. Le rôle n'est jamais renommé en `patient`. Le pont P36 crée une observation P17 dont les rôles conservent cette distinction.

## Limites
Une seule proposition, un seul clitique indirect, temps simples explicitement lexicalisés. Pas de COD simultané, de double clitique, de négation, de temps composés ou de complément implicite déduit. Les tests sont internes et non indépendants.

## Tests
`python -m unittest discover -s RECHERCHE_D/d5_p45 -p "test_*.py" -v`
