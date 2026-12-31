# ARCHITECTURE — MEC-LLM V34

**Version de référence** : `MEC-LLM V33` (copie isolée dans `BASE_V33/`).  
**Environnement** : Python 3.13.18.  
**Mission** : Agent opérationnel, exécution, observation et adaptation en environnement dynamique.

## Modules
1. `mec_environnement_v34.py` — Boîte noire dynamique (état caché privé, incidents programmés).
2. `mec_observation_v34.py` — Perception datée et détection de contradictions.
3. `mec_decision_v34.py` — Choix d'action sûre (`equilibre`, `glouton_cout`, `glouton_rapide`) ou `ABSTENTION`.
4. `mec_execution_v34.py` — Soumission contrôlée (`EXECUTEE`, `ECHOUEE`, `REFUSEE`, `NON_SOUMISE`).
5. `mec_prediction_resultat_v34.py` — Prévision scellée SHA-256 avant exécution et comparaison après.
6. `mec_revision_modele_v34.py` — Révision traçable sans promotion automatique à `VALIDEE`.
7. `mec_mission_v34.py` — Boucle opérationnelle complète avec arrêt de sécurité anti-boucle.
8. `mec_verification_operationnelle_v34.py` — Vérificateur indépendant de sécurité et d'objectif.
9. `mec_auditeur_v34.py` — Auditeur indépendant reconstruisant les empreintes SHA-256 du journal.
