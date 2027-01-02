# D5-P110 — Extracteur de surface français

## Exemple
```python
from extracteur_surface_fr import construire_lot, construire_exemples_train
from adaptateurs_baselines import construire_lexique_train, predire

train = construire_lot([
    {"case_id": "T1", "surface": "Le chat dort."},
    {"case_id": "T2", "surface": "La porte est ouverte."},
])
exemples = construire_exemples_train(train, {
    "T1": "PHRASE_1",
    "T2": "PHRASE_2",
})
modele_b1 = construire_lexique_train(exemples)

val = construire_lot([
    {"case_id": "V1", "surface": "Le chat dort."},
    {"case_id": "V2", "surface": "Le chien court."},
])
predictions = predire(val, "B1", modele_b1)
```

Les étiquettes TRAIN sont passées séparément. Les cas de validation ne portent
aucune étiquette et ne servent pas à construire le modèle.

## Limite
L'extracteur observe la forme de surface uniquement. Il ne reconnaît pas la
grammaire française et ne prouve pas qu'une règle est comprise.
