# ARCHITECTURE — MEC-LLM V26

**Version de référence** : `MEC-LLM V25.1` (copie isolée dans `BASE_V25_1/`).  
**Environnement** : Python 3.13.18.  
**Domaine initial** : Français.

## Modules

1. `mec_acquisition_v26.py` — **Expérience A (Acquisition)** : enregistrement traçable des mots, sens/définitions (polysémie non fusionnée), catégories grammaticales, concepts et faits ; détection des doublons, incomplétudes, statuts refusés et contradictions directes ; aucune promotion automatique d'une hypothèse en fait `ACQUIS`.
2. `mec_comprehension_v26.py` — **Expérience B (Compréhension structurée)** : extracteur grammatical français déterministe (sujet, verbe, objet, propriété, négation, relation, condition, quantificateur, cause, inconnu).
3. `mec_questions_v26.py` — **Expérience C (Questions inédites)** : interface de questionnement retournant résultat, statut (`ACQUIS`, `DEDUIT`, `CONTREDIT`, `INCONNU`, `A_VERIFIER`, `AMBIGU`), prémisses réelles, règle et étapes.
4. `mec_generalisation_v26.py` — **Expérience D (Généralisation scellée)** : protocole strict A → G avec fermeture de mémoire et empreinte SHA-256 des prédictions **avant** révélation des vérités de référence.
5. `mec_explications_v26.py` — **Expérience E (Explication vérifiable)** : auditeur indépendant vérifiant l'existence de chaque prémisse en mémoire et la validité de chaque règle citée.
6. `mec_tests_v26.py` — Suite expérimentale automatisée générant les registres JSON et le bilan des 17 contrôles.
