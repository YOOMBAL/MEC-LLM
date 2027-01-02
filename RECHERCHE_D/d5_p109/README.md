# D5-P109 — Adaptateurs baselines D5-P56

## Contrat d'entrée
Chaque ligne JSONL :
```json
{"case_id":"C001","input":{"surface":"Le chat dort.","features":{"lexical_key":"chat","genre":"m"}}}
```

## Baselines
- B0 : `python -m adaptateurs_baselines --system-id B0`
- B1 : `python -m adaptateurs_baselines --system-id B1 --model-json lexique_train.json`
- B2 : `python -m adaptateurs_baselines --system-id B2 --model-json motifs_geles.json`

Les prédictions JSONL respectent le contrat P56. Les modèles B1/B2 doivent être
gelés avant l'évaluation. B1 se construit par `construire_lexique_train`.
B2 utilise des motifs déclarés par l'équipe, pas des règles induites.

## Limite
Le module ne transforme pas le texte en caractéristiques. Ne pas présenter ces
baselines comme des systèmes linguistiques autonomes ni comme le système M.
