"""
mec_evaluation_strategies_v44.py — MEC-LLM V44 : Évaluation longitudinale
==========================================================================
"""
from __future__ import annotations

from typing import Any


def evaluer_progression(erreur_avant: float, erreur_apres: float) -> dict[str, Any]:
    return {
        "erreur_avant": erreur_avant,
        "erreur_apres": erreur_apres,
        "amelioration": erreur_apres < erreur_avant,
        "gain": round(erreur_avant - erreur_apres, 4),
    }
