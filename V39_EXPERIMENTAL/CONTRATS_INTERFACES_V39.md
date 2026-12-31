# CONTRATS D'INTERFACES — MEC-LLM V39

Cycle cognitif unifié :
`PERCEPTION → COMPRÉHENSION → CONTEXTE → MÉMOIRE → RAISONNEMENT → PLANIFICATION → DÉCISION → ACTION CONTRÔLÉE → OBSERVATION → APPRENTISSAGE → RÉVISION → COMMUNICATION`

| Étape | Entrée | Sortie | État / Abstention |
|---|---|---|---|
| Compréhension | `demande: str`, `faits: dict` | `intentions`, `manquants` | `ABSTENTION_INFO_MANQUANTE` |
| État cognitif | `EtatCognitifV39` | Snapshot traçable (7 épistémicités) | Aucune promotion auto d'hypothèse |
| Planification | `objectif`, `contraintes`, `ressources` | `plan` (étapes + justification) | Révision sur imprévu |
| Contrôle d'action | `action`, `preconditions` | `SIMULEE` / `REFUSEE` / `IMPOSSIBLE` | Jamais destructive |
| Apprentissage | `prediction`, `observation` | `diagnostic`, `correction` | Traçable avec origine |
| Trace cognitive | Cycle complet | `dict` JSON scellable SHA-256 | Vérifiée par `mec_auditeur_v39.py` |
