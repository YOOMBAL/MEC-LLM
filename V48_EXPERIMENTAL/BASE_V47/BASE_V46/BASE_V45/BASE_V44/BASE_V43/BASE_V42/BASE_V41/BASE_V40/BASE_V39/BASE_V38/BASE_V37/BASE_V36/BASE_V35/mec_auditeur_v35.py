"""
mec_auditeur_v35.py — MEC-LLM V35 : Auditeur indépendant
=========================================================
Vérifie l'intégrité SHA-256 des prédictions scellées et refuse toute
promotion automatique d'une règle au rang universel.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any


def auditer_scellement(res: dict[str, Any]) -> bool:
    calc = hashlib.sha256(
        json.dumps({"hyp": res["hypothese"], "entree": res["entree"], "pred": res["prediction"]},
                   ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()
    return calc == res.get("sha256_prediction")


def auditer_regle_modele(regle: dict[str, Any]) -> bool:
    return regle.get("universelle") is False and bool(regle.get("provenance"))
