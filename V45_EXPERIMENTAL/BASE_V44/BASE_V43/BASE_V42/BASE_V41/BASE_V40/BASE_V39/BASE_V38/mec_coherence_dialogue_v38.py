"""
mec_coherence_dialogue_v38.py — MEC-LLM V38 : Cohérence du dialogue
====================================================================
Vérifie l'absence de contradiction entre une nouvelle réponse et le contexte.
"""
from __future__ import annotations

from typing import Any

from mec_contexte_conversationnel_v38 import ContexteConversationnelV38


def verifier_coherence(ctx: ContexteConversationnelV38, cle: str, nouvelle_valeur: Any) -> dict[str, Any]:
    existant = ctx.retrouver_fait(cle)
    if existant is None:
        return {"coherent": True, "statut": "NOUVEAU"}
    if existant["valeur"] == nouvelle_valeur:
        return {"coherent": True, "statut": "CONFIRME"}
    return {
        "coherent": False, "statut": "CONTRADICTION_AVEC_TOUR",
        "tour_precedent": existant["tour_id"],
        "ancienne_valeur": existant["valeur"],
        "nouvelle_valeur": nouvelle_valeur,
    }
