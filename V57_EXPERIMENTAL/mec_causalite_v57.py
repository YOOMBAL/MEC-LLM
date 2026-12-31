"""
M05 — mec_causalite_v57.py
Évaluation causale par intervention simulée (avant/après).
"""
from __future__ import annotations


def tester_intervention(avant: float, apres: float, delta_x: float) -> dict:
    if delta_x == 0:
        return {"statut": "HYPOTHESE_CAUSALE", "effet": 0.0, "etayee": False}
    effet = apres - avant
    return {
        "statut": "CAUSALITE_ETAYEE_SIMULEE" if effet != 0 else "AUCUN_EFFET_OBSERVE",
        "effet": round(effet, 4),
        "etayee": effet != 0,
    }
