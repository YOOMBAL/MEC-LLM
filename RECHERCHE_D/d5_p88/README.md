# D5-P88 — Confrontation d'hypothèses concurrentes

P88 compare au moins deux hypothèses évaluées par P87 sur **la même empreinte
de corpus** et exactement **les mêmes paires de formes**. Il refuse les
comparaisons qui changeraient simultanément le corpus ou les cibles mesurées.

## Usage

```python
from comparer_hypotheses import comparer_hypotheses

resultat = comparer_hypotheses([
    {"hypothese_id": "H-A", "rapport_p87": rapport_p87_a},
    {"hypothese_id": "H-B", "rapport_p87": rapport_p87_b},
], support_documents_minimal=2)
```

Chaque rapport P87 doit contenir un seul concept. Les identifiants d'hypothèse
sont des noms neutres ; ils ne doivent pas encoder une conclusion.

## Comparaison

Trois dimensions sont rapportées :
- minimum de documents d'évaluation où chaque paire est observée ;
- effet moyen observé moins contrôle par permutation ;
- proportion de paires dépassant le quantile 95 % du contrôle P87 ;
- fidélité entre la similarité observée sur TRAIN et celle mesurée en évaluation
  (1 moins l'écart absolu, borné entre 0 et 1).

Une hypothèse domine exploratoirement une autre seulement si elle n'est
inférieure sur aucune de ces quatre dimensions et lui est strictement supérieure
sur au moins une. En cas de compromis, le résultat reste NON_DEPARTAGE.
Si la réplication est insuffisante, la comparaison est suspendue.

## Garanties et limites

- même corpus d'évaluation (empreinte identique) ;
- mêmes paires de formes ;
- aucun accès au texte brut ni réapprentissage ;
- aucune décision automatique de validation ;
- aucune interprétation sémantique produite.

Une domination exploratoire ne signifie pas que l'hypothèse est vraie. Les
indicateurs restent sensibles au corpus, au protocole P87 et aux hypothèses
préenregistrées. Une revue humaine indépendante demeure nécessaire.
