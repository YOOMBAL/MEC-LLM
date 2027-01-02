# D5-P118 — Lanceur de comparaison appariée M/A

P118 exécute les adaptateurs MEC réels :
- M = P115 (M13 Perception + M14 Sémantique V61)
- A = P116 (même moteur, annotations morphologiques verbales M13 retirées)

Les deux systèmes reçoivent exactement les mêmes cas. Le lanceur enregistre
et hache les deux flux de prédictions avant d'ouvrir le fichier séparé des
références. Le scoring est ensuite effectué par P117, sur les dimensions D1-D7.

## Format des fichiers

Cases JSONL : case_id, input, partition, category.
Références JSONL : case_id, expected.abstain, expected.dimensions (D1-D7).

La catégorie reste dans les métadonnées et n'est pas transmise aux adaptateurs.
Les références ne sont jamais transmises aux processus M/A.

## Exécution

Depuis la racine du dépôt :

    python -m unittest discover -s RECHERCHE_D/d5_p118 -p "test_*.py" -v

    python RECHERCHE_D/d5_p118/runner_comparaison_m_a.py --cases cases_dev.jsonl --references references_dev.jsonl --output-dir resultats_M_A

Fichiers produits :
- predictions_M.jsonl
- predictions_A.jsonl
- rapport_dimensionnel_M_A.json
- manifest_comparaison_M_A.json
- analyse_statistique_M_A.json
- bootstrap_documentaire_M_A.json

## Limites de sécurité et scientifiques

Les adaptateurs sont lancés dans des sous-processus avec répertoires temporaires
distincts. P118 ne coupe pas le réseau, ne limite pas la mémoire OS et ne prouve
pas un sandbox. Ce lanceur ne doit pas être utilisé pour ouvrir une vraie VAL
aveugle tant que l'isolation OS/réseau requise par P56 n'est pas mise en place.

Les essais CI utilisent une phrase de contrôle synthétique. Ils testent la
mécanique M/A et le scorer, pas l'apprentissage indépendant du français.


## Analyse statistique automatique P119

Chaque campagne calcule désormais aussi `analyse_statistique_M_A.json` :
intervalles de Wilson à 95 %, tests exacts bilatéraux de McNemar sur la
comparaison stricte et les dimensions applicables, puis correction
Holm-Bonferroni. Le manifeste contient l'empreinte SHA-256 de ce rapport.
Les tests et p-values restent descriptifs et ne prouvent pas la généralisation
sur une VAL indépendante.


Si le fichier cases JSONL fournit un champ facultatif `document_id`, P118
transmet uniquement ce mapping au scorer, jamais aux adaptateurs. P120 calcule
des intervalles par bootstrap de documents. Sans mapping complet et au moins
deux documents, le résultat reste explicitement NON_ESTIMABLE.
