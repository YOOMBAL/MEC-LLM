"""
mec_questions_reponses_v38.py — MEC-LLM V38 : Questions / Réponses traçables
=============================================================================
Répond à partir du contexte conversationnel sans inventer d'information.
"""
from __future__ import annotations

from typing import Any

from mec_contexte_conversationnel_v38 import ContexteConversationnelV38


def repondre_question_contexte(ctx: ContexteConversationnelV38, cle: str) -> dict[str, Any]:
    fait = ctx.retrouver_fait(cle)
    if fait is None:
        return {
            "cle": cle, "statut": "INCONNU", "valeur": None,
            "source_tour": None, "justification": f"aucune information sur '{cle}' dans la conversation",
        }
    return {
        "cle": cle, "statut": "TROUVE_CONTEXTE", "valeur": fait["valeur"],
        "source_tour": fait["tour_id"],
        "justification": f"mentionne au tour {fait['tour_id']}",
    }
