"""
mec_identification_concepts_v42.py — MEC-LLM V42 : Identification & normalisation
================================================================================
Distingue identité certaine, synonymie probable et concepts différents sans
fusionner automatiquement deux termes proches.
"""
from __future__ import annotations

from typing import Any

SYNONYMES_PROBABLES = {
    frozenset({"voiture", "automobile"}),
    frozenset({"voiture", "véhicule automobile"}),
    frozenset({"automobile", "véhicule automobile"}),
}


def comparer_concepts(a: str, b: str) -> dict[str, Any]:
    an, bn = a.strip().lower(), b.strip().lower()
    if an == bn:
        return {"a": a, "b": b, "statut": "IDENTITE_CERTAINE", "fusion_auto": False}
    if frozenset({an, bn}) in SYNONYMES_PROBABLES:
        return {"a": a, "b": b, "statut": "SYNONYMIE_PROBABLE", "fusion_auto": False}
    return {"a": a, "b": b, "statut": "CONCEPTS_DIFFERENTS", "fusion_auto": False}
