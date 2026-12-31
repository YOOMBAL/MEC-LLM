# ARCHITECTURE — MEC-LLM V27

**Version de référence** : `MEC-LLM V26` (copie isolée dans `BASE_V26/`).  
**Environnement** : Python 3.13.18.  
**Mission** : Compréhension du français naturel et du contexte.

## Modules

1. `mec_paraphrases_v27.py` — Normalisation de paraphrases vers forme canonique `(sujet, relation, objet)` avec trace de la règle (`PARAPHRASE_APPARTIENT_A`, `PARAPHRASE_EST_CELLE_DE`, `PARAPHRASE_POSSESSION_DIRECTE`).
2. `mec_contexte_v27.py` — Suivi d'entités et résolution d'anaphores (`il`, `elle`, `celui-ci`, `celle-ci`) ; renvoie explicitement `AMBIGU` si plusieurs antécédents compatibles existent.
3. `mec_sens_contextuel_v27.py` — Désambiguïsation contextuelle par indices lexicaux (`avocat`, `souris`, `banque`) ; renvoie `AMBIGU` en cas d'absence d'indice ou d'égalité.
4. `mec_comprehension_v27.py` — Pipeline unifié combinant coréférence, analyse V26, paraphrases étendues et polysémie contextuelle ; distingue `REUSSI`, `AMBIGU` et `INSUFFISANT`.
5. `mec_tests_v27.py` — Suite automatisée avec scellement SHA-256 des prédictions avant révélation des vérités.
