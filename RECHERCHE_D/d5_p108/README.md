# D5-P108 — Orchestrateur du cycle expérimental

Module de coordination P105 → P106 → P107.

## API minimale

```python
from orchestrer_cycle_experimental import preparer_cycle, integrer_resultat_cycle

preparation = preparer_cycle(
    hypotheses=[{"id": "H1", "proposition": "Si A, alors B."}],
    observations_par_hypothese={"H1": []},
    experiences=[{
        "id": "EXP-1",
        "action": "COLLECTER_PREMIERE_OBSERVATION_TRACABLE",
        "partition": "VALIDATION",
        "hypotheses_cibles": ["H1"],
        "forme_proposee": "Collecter une occurrence nouvelle.",
    }],
)
```

Les plans sont classés, pas exécutés. L'intégration exige ensuite des
observations fournies explicitement, liées au plan et à la bonne partition.

## Tests

```bash
python -m unittest discover -s RECHERCHE_D/d5_p108 -p "test_*.py" -v
```
