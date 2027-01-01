# D5-P79 — Sensibilité des classes au retrait unitaire

**Statut : diagnostic de stabilité interne TRAIN ; aucune évaluation indépendante.**

## Objectif

Une classe P74 peut être due à un petit nombre de phrases. P79 mesure sa dépendance à chaque phrase en retirant successivement une phrase distincte du TRAIN, puis en réinduisant P74 sur les phrases restantes.

## Protocole

1. Normaliser et dédupliquer le TRAIN par séquence de tokens.
2. Induire une fois le modèle complet P74 et extraire les paires internes aux classes.
3. Pour chaque phrase distincte, la retirer et réexécuter P74 sur toutes les autres.
4. Comparer les paires obtenues au modèle complet : paires conservées, perdues, nouvelles et Jaccard.
5. Calculer un taux de rétention pour chaque paire complète et un taux global.
6. Ne conserver que l'empreinte SHA-256 de la phrase retirée, jamais son texte.

## Interprétation

Une paire présente dans tous les modèles de retrait est moins dépendante d'une seule phrase dans ce TRAIN. Une paire qui disparaît après un seul retrait est sensible à l'échantillon.

Les sous-ensembles partagent une grande partie du TRAIN : ce protocole est un diagnostic de sensibilité, pas un TEST indépendant, une validation externe ou une preuve grammaticale.
