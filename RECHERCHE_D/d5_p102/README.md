# D5-P102 — révision guidée par contre-exemples

Module expérimental de proposition d'affinements orthographiques candidats à partir du journal P101.

- `revision_guidee_contre_exemples.py` : induction TRAIN et évaluation séparée.
- `test_revision_guidee_contre_exemples.py` : tests unitaires synthétiques.
- `NOTE_EXPERIMENTALE_P102.md` : protocole, portée et limites.

Exécution depuis la racine du dépôt :

```bash
python -m unittest discover -s RECHERCHE_D/d5_p102 -p "test_*.py" -v
```

Aucune règle n'est validée ni activée automatiquement.
