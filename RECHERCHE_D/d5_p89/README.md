# D5-P89 — Dossier reproductible de confrontation

P89 relie les étapes suivantes sans fusionner leurs responsabilités :

1. P83 : fournit une hypothèse de regroupement non interprétée.
2. P87 : confronte chaque hypothèse au même corpus documentaire et au même protocole de permutation.
3. P88 : compare les rapports P87 sur les mêmes paires et le même corpus.

P87 conserve la similarité de chaque hypothèse sur son TRAIN et mesure sa
fidélité au score observé sur le corpus d'évaluation. Ainsi, deux hypothèses
portant sur les mêmes paires peuvent être départagées si leurs preuves TRAIN
diffèrent et si l'une transfère mieux que l'autre.

## API

```python
from dossier_confrontation import construire_dossier_confrontation

dossier = construire_dossier_confrontation(
    [
        {"hypothese_id": "H-A", "rapport_p83": rapport_p83_a},
        {"hypothese_id": "H-B", "rapport_p83": rapport_p83_b},
    ],
    documents_evaluation,
    repetitions_permutation=199,
    graine=8901,
)
```

Chaque document d'évaluation a la forme :
```python
{"document_id": "doc-1", "phrases": ["Le chat dort.", "Le chien dort."]}
```

Le dossier conserve les identifiants et l'empreinte du corpus, mais pas les textes
sources. Son empreinte SHA-256 permet de détecter une modification ultérieure.

## Conditions de comparaison

- Au moins deux hypothèses et deux documents.
- Toutes les hypothèses reçoivent le même corpus d'évaluation.
- P88 refuse des empreintes de corpus ou des ensembles de paires différents.
- Même nombre de permutations et même graine pour les appels P87.
- Aucun gagnant automatique, aucune validation sémantique.

Les identifiants de documents doivent être vérifiés par le responsable de campagne :
le code ne peut pas prouver que deux documents proviennent de sources éditoriales
indépendantes. Les jeux de test sont synthétiques et ne démontrent pas de découverte
sur le français.
