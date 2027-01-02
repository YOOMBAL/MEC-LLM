# D5-P112 — Lanceur de campagne à dévoilement tardif

Le lanceur exécute une campagne reproductible B0/B1 et, facultativement, B2.
Il lit TRAIN et les surfaces d'évaluation, construit les modèles, produit puis
persiste les prédictions, et seulement ensuite lit le fichier des références.
Les empreintes SHA-256 des entrées et prédictions sont consignées.

## Format JSONL

TRAIN : une ligne par exemple avec exactement case_id, surface, label.
Surfaces : exactement case_id, surface.
Références : exactement case_id, label. Le fichier doit rester sous le contrôle
du dépositaire jusqu'à la fin de la génération des prédictions.

## Exécution

    python -m unittest discover -s RECHERCHE_D/d5_p112 -p "test_*.py" -v

    python RECHERCHE_D/d5_p112/runner_campagne.py --train train.jsonl --surfaces val_surfaces.jsonl --references val_references.jsonl --partition VALIDATION --output-dir resultats

Ajouter --b2-model modele_b2_gelee.json pour inclure B2.

## Garantie et limite

L'ordre du programme retarde réellement l'ouverture du fichier de références
jusqu'à la persistance des prédictions. Cela ne prouve pas qu'un opérateur ou
système externe n'a jamais vu ces références. Les fichiers, le processus
d'annotation et le gel de B2 doivent être contrôlés séparément. Le lanceur ne
détermine pas si les données sont synthétiques ou réelles.
