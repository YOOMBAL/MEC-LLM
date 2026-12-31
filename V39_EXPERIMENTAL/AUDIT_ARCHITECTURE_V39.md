# AUDIT ARCHITECTURE — MEC-LLM V39 (référence V38)

Inventaire complet issu de `BASE_V38/` (`INVENTAIRE_MODULES_V39.json`, `DEPENDANCES_V39.json`).

| Module V38 | Exports | Classification |
|---|---|---|
| `mec_intentions_v38.py` | `detecter_intentions` | Opérationnelle avec limites (motifs lexicaux) |
| `mec_contexte_conversationnel_v38.py` | `ContexteConversationnelV38` | Opérationnelle vérifiée |
| `mec_coreference_v38.py` | `resoudre_reference` | Opérationnelle avec limites (lexique de genres) |
| `mec_demandes_v38.py` | `analyser_demande` | Opérationnelle vérifiée |
| `mec_questions_reponses_v38.py` | `repondre_question_contexte` | Opérationnelle vérifiée |
| `mec_generation_reponse_v38.py` | `formuler_reponse` | Opérationnelle avec limites (gabarits déterministes) |
| `mec_coherence_dialogue_v38.py` | `verifier_coherence` | Opérationnelle vérifiée |
| `mec_reparation_dialogue_v38.py` | `appliquer_correction` | Opérationnelle vérifiée |
| `mec_dialogue_v38.py` | `DialogueV38` | Opérationnelle avec limites (n'appelle pas encore `coreference` ni `coherence` automatiquement) |
| `mec_auditeur_v38.py` | `auditer_qr`, `sceller_sha256` | Opérationnelle vérifiée |

**Constat clé** : aucune dépendance circulaire. En V38, `coreference`, `demandes` et `coherence` n'étaient pas encore orchestrés dans `DialogueV38`. **V39 résout cette fragmentation** via un orchestrateur cognitif central et un état cognitif explicite.
