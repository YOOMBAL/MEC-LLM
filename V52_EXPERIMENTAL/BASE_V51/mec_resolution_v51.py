"""
mec_resolution_v51.py — MEC-LLM V51 : M06 Multi-domaines & M07 Multi-contraintes
=================================================================================
"""
from __future__ import annotations

from typing import Any


def resoudre_multi_contraintes(options: list[dict[str, Any]], max_cout: float, min_qualite: float) -> dict[str, Any]:
    valides = [o for o in options if o.get("cout", 999) <= max_cout and o.get("qualite", 0) >= min_qualite]
    if not valides:
        return {"statut": "AUCUNE_SOLUTION", "solution": None}
    meilleure = min(valides, key=lambda o: o["cout"])
    return {"statut": "RESOLU", "solution": meilleure}
