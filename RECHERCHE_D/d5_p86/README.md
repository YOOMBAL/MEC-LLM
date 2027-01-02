# D5-P86 — Confrontation distributionnelle des concepts

P86 confronte les paires d'un concept candidat P83 à un corpus d'évaluation
fourni séparément. Il reconstruit des profils gauche/droite sur ces phrases,
mesure le support distinct et compare les similarités observées aux scores
conservés dans les preuves P83.

Trois états sont possibles :
- TRANSFERT_DISTRIBUTIONNEL_CORROBORE : toutes les paires sont évaluables et
  respectent les seuils ;
- FRAGILITE_OU_DIVERGENCE_OBSERVEE : une paire évaluable diverge ;
- DONNEES_INSUFFISANTES : une ou plusieurs formes manquent de support.

Exemple :
```python
from confrontation_concepts import confronter_concepts
rapport = confronter_concepts(rapport_p83, phrases_evaluation)
```

Le module ne reçoit aucune annotation sémantique, ne crée aucune définition
et ne valide aucun concept. La qualité dépend du corpus d'évaluation et de
son indépendance réelle. L'appelant doit garantir la séparation TRAIN/TEST.
Les seuils sont des paramètres expérimentaux, non des vérités linguistiques.
