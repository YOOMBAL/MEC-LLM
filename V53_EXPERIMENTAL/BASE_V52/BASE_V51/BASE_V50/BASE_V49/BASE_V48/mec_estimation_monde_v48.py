"""
mec_estimation_monde_v48.py — MEC-LLM V48 : M09 Estimation & M10 Questions actives
===================================================================================
"""
from __future__ import annotations

from typing import Any


def estimer_etat_cache(obs_recente: Any, incertitude: float) -> dict[str, Any]:
    if obs_recente is None:
        return {"statut": "INCONNU", "estimation": None, "incertitude": 1.0, "observation_requise": True}
    return {
        "statut": "ESTIME" if incertitude < 0.7 else "HYPOTHESE",
        "estimation": obs_recente,
        "incertitude": incertitude,
        "observation_requise": incertitude >= 0.5,
    }
