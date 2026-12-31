"""
M07 — mec_refutation_v58.py
Analyse des résultats et réfutation d'une hypothèse incompatible avec une observation.
"""
from __future__ import annotations


def evaluer_refutation(prediction: dict, y_observe: float, tolerance: float = 1e-6) -> dict:
    ecart = abs(prediction["y_predit"] - y_observe)
    refutee = ecart > tolerance
    return {
        "hypothese_id": prediction["hypothese_id"],
        "ecart": round(ecart, 4),
        "refutee": refutee,
        "statut": "REFUTEE" if refutee else "CORROBOREE_PROVISOIRE",
    }
