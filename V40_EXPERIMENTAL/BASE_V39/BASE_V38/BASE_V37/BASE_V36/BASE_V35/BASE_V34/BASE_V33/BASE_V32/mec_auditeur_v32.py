"""
mec_auditeur_v32.py — MEC-LLM V32 : Auditeur indépendant
=========================================================
Vérifie :
  - l'intégrité SHA-256 des prédictions ;
  - qu'une succession temporelle seule n'est jamais déclarée causale ;
  - qu'une simulation ne modifie pas le modèle réel.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any


def auditer_prediction(pred: dict[str, Any]) -> bool:
    sans_sha = {k: v for k, v in pred.items() if k != "sha256_prediction"}
    calc = hashlib.sha256(json.dumps(sans_sha, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    return calc == pred.get("sha256_prediction")


def auditer_causalite(res: dict[str, Any], intervention_fournie: bool) -> bool:
    if not intervention_fournie and res.get("est_causal") is True:
        return False
    return True
