"""
mec_apprentissage_experimental_v35.py — MEC-LLM V35 : Apprentissage expérimental
===============================================================================
Cycle : prédiction scellée SHA-256 -> observation -> mise à jour des hypothèses
-> conservation des hypothèses réfutées dans l'historique.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any, Callable


def tester_et_sceller(
    hyp_nom: str,
    hyp_fn: Callable[[dict[str, Any]], bool],
    oracle_fn: Callable[[dict[str, Any]], bool],
    entree: dict[str, Any],
) -> dict[str, Any]:
    pred = bool(hyp_fn(entree))
    sha = hashlib.sha256(
        json.dumps({"hyp": hyp_nom, "entree": entree, "pred": pred},
                   ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()
    reel = bool(oracle_fn(entree))
    return {
        "hypothese": hyp_nom,
        "entree": entree,
        "prediction": pred,
        "sha256_prediction": sha,
        "reel": reel,
        "confirmee": (pred == reel),
    }
