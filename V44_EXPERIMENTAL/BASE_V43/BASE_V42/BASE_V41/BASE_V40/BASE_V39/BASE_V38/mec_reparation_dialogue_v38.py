"""
mec_reparation_dialogue_v38.py — MEC-LLM V38 : Réparation de la communication
==============================================================================
Gère la clarification, la correction et la mise à jour tracée du contexte.
"""
from __future__ import annotations

from typing import Any

from mec_contexte_conversationnel_v38 import ContexteConversationnelV38


def appliquer_correction(
    ctx: ContexteConversationnelV38,
    cle: str,
    nouvelle_valeur: Any,
    tour_id: int,
) -> dict[str, Any]:
    ancien = ctx.retrouver_fait(cle)
    ancienne_val = ancien["valeur"] if ancien else None
    ctx.memoriser_fait(cle, nouvelle_valeur, tour_id)
    return {
        "statut": "CORRIGE",
        "cle": cle,
        "ancienne_valeur": ancienne_val,
        "nouvelle_valeur": nouvelle_valeur,
        "tour_correction": tour_id,
    }
