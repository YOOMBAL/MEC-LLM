"""
mec_experimentation_v31.py — MEC-LLM V31 : Protocole d'expérimentation scellée
===============================================================================
Cycle : hypothèse -> prédiction scellée SHA-256 -> exécution boîte noire ->
comparaison -> conservation ou rejet documenté.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any, Callable

from mec_environnement_v31 import EnvironnementBoiteNoireV31


def executer_experience_scellee(
    env: EnvironnementBoiteNoireV31,
    hypothese_nom: str,
    hypothese_fn: Callable[[dict[str, Any]], bool],
    entree: dict[str, Any],
) -> dict[str, Any]:
    prediction = bool(hypothese_fn(entree))
    scelle = json.dumps(
        {"hypothese": hypothese_nom, "entree": entree, "prediction": prediction},
        ensure_ascii=False, sort_keys=True,
    ).encode("utf-8")
    sha256_pred = hashlib.sha256(scelle).hexdigest()

    obs = env.observer(entree)
    reel = obs["sortie"]
    confirmee = (prediction == reel)
    return {
        "hypothese": hypothese_nom,
        "appel_id": obs["appel_id"],
        "entree": entree,
        "prediction": prediction,
        "sha256_prediction": sha256_pred,
        "reel": reel,
        "confirmee": confirmee,
        "decision": "CONSERVEE" if confirmee else "REJETEE",
    }
