"""
mec_demandes_v38.py — MEC-LLM V38 : Compréhension des demandes
===============================================================
Distingue les informations disponibles des informations indispensables manquantes.
"""
from __future__ import annotations

from typing import Any


def analyser_demande(requis: list[str], disponibles: dict[str, Any]) -> dict[str, Any]:
    manquants = [r for r in requis if r not in disponibles or disponibles[r] is None]
    if manquants:
        return {
            "statut": "INCOMPLETE",
            "manquants": manquants,
            "question_clarification": f"Pouvez-vous préciser : {', '.join(manquants)} ?",
        }
    return {"statut": "COMPLETE", "manquants": [], "question_clarification": None}
