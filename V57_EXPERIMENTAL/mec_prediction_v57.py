"""
M07 — mec_prediction_v57.py
Prédictions vérifiables scellées par SHA-256 avant observation.
"""
from __future__ import annotations

import hashlib
import json

from mec_simulation_v57 import simuler_modele


def produire_prediction_scellee(modele: dict, x: float, incertitude: float = 0.0) -> dict:
    sim = simuler_modele(modele, x)
    pred = {
        "modele_id": modele["id"],
        "x": x,
        "y_predit": sim["y_simule"],
        "incertitude": incertitude,
        "statut": "SCELLEE_AVANT_OBSERVATION",
    }
    pred["sceau_sha256"] = hashlib.sha256(json.dumps(pred, sort_keys=True).encode("utf-8")).hexdigest()
    return pred
