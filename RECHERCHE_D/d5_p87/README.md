# D5-P87 — Audit des coïncidences distributionnelles

P87 confronte les paires d'un rapport P83 à plusieurs documents d'évaluation
distincts. Il mesure la répétition documentaire des profils gauche/droite et
compare le signal observé à un contrôle nul obtenu en permutant l'ordre des
tokens dans chaque phrase.

## API

```python
from audit_coincidence import auditer_coincidence
rapport = auditer_coincidence(
    rapport_p83,
    [
        {"document_id": "doc-1", "phrases": ["Le chat dort.", "Le chien dort."]},
        {"document_id": "doc-2", "phrases": ["Un chat avance.", "Un chien avance."]},
    ],
    repetitions_permutation=199,
    graine=8701,
    support_documents_minimal=2,
)
```

Les identifiants doivent correspondre à des documents réellement distincts.
Le module refuse les phrases identiques entre documents, mais ne peut pas
vérifier l'indépendance éditoriale ni les droits des sources.

Pour chaque paire, P87 conserve aussi la similarité mesurée sur TRAIN par P83,
la similarité moyenne observée sur l'évaluation, l'écart absolu entre les deux
et une fidélité bornée entre 0 et 1 (1 - écart absolu). Cette mesure permet à P88
de comparer des hypothèses qui ciblent les mêmes paires mais dont les preuves
d'entraînement diffèrent.

## Interprétation prudente

- `REPLICATION_DOCUMENTAIRE_INSUFFISANTE` : pas assez de documents contiennent les deux formes.
- `SIGNAL_SUPERIEUR_AU_CONTROLE_A_REEXAMINER` : signal observé au-dessus du quantile empirique 95 % du contrôle.
- `COINCIDENCE_POSSIBLE_OU_SIGNAL_NON_DISTINGUE` : résultat non séparé du contrôle.

Ce contrôle n'est ni un test statistique universel, ni une validation sémantique.
Les documents synthétiques des tests vérifient le code, pas une découverte sur le français.
