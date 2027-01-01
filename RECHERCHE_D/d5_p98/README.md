# D5-P98 — composition de relations candidates

- composition_relations.py : induction d'arêtes de co-occupation sur TRAIN,
  composition indépendante de chemins A-B-C, puis évaluation directe A-C sur TEST.
- test_composition_relations.py : tests unitaires synthétiques.
- NOTE_EXPERIMENTALE_P98.md : protocole, interprétation et limites.

Depuis la racine du dépôt :

    python -m unittest discover -s RECHERCHE_D/d5_p98 -p "test_*.py" -v

Aucune règle linguistique n'est validée par cette expérience.
