"""
M08 — mec_observations_v57.py
Confrontation entre prédiction scellée et observation réelle.
"""
from __future__ import annotations


def confronter(prediction: dict, y_observe: float, tolerance: float = 0.5) -> dict:
    ecart = abs(prediction["y_predit"] - y_observe)
    if ecart <= tolerance:
        verdict = "PREDICTION_CORRECTE"
    elif ecart <= tolerance * 3:
        verdict = "PREDICTION_PARTIELLE"
    else:
        verdict = "PREDICTION_INCORRECTE"
    return {
        "modele_id": prediction["modele_id"],
        "y_predit": prediction["y_predit"],
        "y_observe": y_observe,
        "ecart": round(ecart, 4),
        "verdict": verdict,
    }
