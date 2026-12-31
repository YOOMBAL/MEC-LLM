"""
mec_simulation_v47.py — MEC-LLM V47 : M05 Prédiction, M06 Exécution, M07 Imprévus
==================================================================================
"""
from __future__ import annotations

from typing import Any


def predire_consequence(action: str, attendu: Any) -> dict[str, Any]:
    return {"action": action, "prediction": attendu, "figee": True}


def executer_et_observer(pred: dict[str, Any], reel_cache: Any, imprevu: str | None = None) -> dict[str, Any]:
    ecart = (pred["prediction"] != reel_cache) or (imprevu is not None)
    return {
        "action": pred["action"],
        "prediction_conservee": pred["prediction"],
        "observation": reel_cache,
        "imprevu": imprevu,
        "ecart_detecte": ecart,
        "statut": "IMPREVU" if imprevu else ("REUSSI" if not ecart else "ECART"),
    }
