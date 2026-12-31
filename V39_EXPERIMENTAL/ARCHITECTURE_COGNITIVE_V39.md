# ARCHITECTURE COGNITIVE — MEC-LLM V39

V39 est une **architecture cognitive intégrée** reliant réellement les modules hérités de `BASE_V38/` (intentions, contexte conversationnel, coréférence, demandes, Q/R, cohérence, réparation, génération) à 7 nouveaux composants centraux :

1. `mec_etat_cognitif_v39.py` — État cognitif explicite à 7 catégories épistémiques.
2. `mec_planificateur_v39.py` — Planification sous contraintes et révision dynamique.
3. `mec_controleur_action_v39.py` — Exécution simulée et contrôlée (jamais destructive).
4. `mec_apprentissage_integre_v39.py` — Diagnostic d'écart prédiction/observation et correction ciblée.
5. `mec_trace_cognitive_v39.py` — Trace structurée en 18 champs scellable SHA-256.
6. `mec_orchestrateur_cognitif_v39.py` — Boucle cognitive complète avec **drapeaux d'ablation**.
7. `mec_auditeur_v39.py` — Audit indépendant (intégration, provenance, scellement, abstention).
