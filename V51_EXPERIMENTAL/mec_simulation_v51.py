"""
mec_simulation_v51.py — MEC-LLM V51 : M08 Simulation & prédiction
==================================================================
"""
from __future__ import annotations

from typing import Any


def simuler_et_comparer(etat_initial: float, delta: float, observe: float) -> dict[str, Any]:
    predit = round(etat_initial + delta, 4)
    return {
        "etat_initial": etat_initial,
        "prediction": predit,
        "observation": observe,
        "ecart": round(observe - predit, 4),
        "conforme": predit == observe,
    }
