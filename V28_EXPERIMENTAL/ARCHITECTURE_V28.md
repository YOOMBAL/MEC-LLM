# ARCHITECTURE — MEC-LLM V28

**Version de référence** : `MEC-LLM V27` (copie isolée dans `BASE_V27/`).  
**Environnement** : Python 3.13.18.  
**Mission** : Compréhension de textes français longs, complexes et inconnus.

## Modules

1. `mec_texte_v28.py` — **Axe A** : segmentation document → paragraphes → phrases avec identifiants stables (`DOC_P{i}_S{j}`) et offsets exacts.
2. `mec_syntaxe_v28.py` — **Axes B, E, F** : analyse de subordonnées conditionnelles, causales, exceptions, concessions, relatives, négations et repères temporels ; distinction `AFFIRME` vs `CONDITIONNEL`.
3. `mec_coref_longue_v28.py` — **Axe C** : coréférence inter-paragraphes avec conservation des antécédents candidats et signalement explicite `AMBIGU`.
4. `mec_coherence_v28.py` — **Axes D, E, F** : classification `contradiction_reelle` / `evolution_temporelle` / `conditionnel_non_contradictoire` / `complementaire`.
5. `mec_questions_v28.py` — **Axe G** : réponses multi-passages traçables (`ECRIT`, `DEDUIT`, `CONTREDIT`, `INCONNU`) avec IDs de passages sources.
6. `mec_tests_v28.py` — **Axe H** : suite automatisée multi-domaines avec scellement SHA-256.
