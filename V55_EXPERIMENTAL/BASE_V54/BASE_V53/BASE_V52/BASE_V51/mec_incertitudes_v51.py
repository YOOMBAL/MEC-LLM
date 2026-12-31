"""
mec_incertitudes_v51.py — MEC-LLM V51 : M09 Incertitudes & contradictions
==========================================================================
"""
from __future__ import annotations

from typing import Any


def evaluer_certitude(observations: list[Any], complet: bool) -> dict[str, Any]:
    if not complet:
        return {"statut": "ABSTENTION_INCOMPLET", "valeur": None}
    if len(set(observations)) > 1:
        return {"statut": "CONTRADICTOIRE", "valeur": None}
    if not observations:
        return {"statut": "INCONNU", "valeur": None}
    return {"statut": "CONFIRME", "valeur": observations[0]}
