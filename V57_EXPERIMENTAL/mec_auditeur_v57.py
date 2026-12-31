"""
M12 — mec_auditeur_v57.py
Audit indépendant des prédictions scellées et des modèles.
"""
from __future__ import annotations

import hashlib
import json


def verifier_sceau_prediction(prediction: dict) -> bool:
    copie = {k: v for k, v in prediction.items() if k != "sceau_sha256"}
    recalcule = hashlib.sha256(json.dumps(copie, sort_keys=True).encode("utf-8")).hexdigest()
    return recalcule == prediction.get("sceau_sha256")
