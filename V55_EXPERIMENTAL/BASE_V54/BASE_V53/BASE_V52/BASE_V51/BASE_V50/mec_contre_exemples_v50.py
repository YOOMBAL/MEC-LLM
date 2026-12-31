"""
mec_contre_exemples_v50.py — MEC-LLM V50 : M06 Contre-exemples & réfutation
============================================================================
"""
from __future__ import annotations

from typing import Any, Callable


def chercher_contre_exemple(regle: Callable[[Any], Any], cas_test: list[tuple[Any, Any]]) -> dict[str, Any]:
    for entree, attendu in cas_test:
        obtenu = regle(entree)
        if obtenu != attendu:
            return {"statut": "REFUTEE", "contre_exemple": {"entree": entree, "attendu": attendu, "obtenu": obtenu}}
    return {"statut": "CONFIRMEE_DANS_LE_PERIMETRE", "contre_exemple": None}
