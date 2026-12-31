"""
M06 — mec_predictions_v58.py
Prédictions expérimentales scellées par SHA-256 avant observation.
"""
from __future__ import annotations

import hashlib
import json


def sceller_prediction(hyp_id: str, x: float, y_predit: float) -> dict:
    pred = {"hypothese_id": hyp_id, "x": x, "y_predit": y_predit, "statut": "SCELLEE"}
    pred["sceau_sha256"] = hashlib.sha256(json.dumps(pred, sort_keys=True).encode("utf-8")).hexdigest()
    return pred
