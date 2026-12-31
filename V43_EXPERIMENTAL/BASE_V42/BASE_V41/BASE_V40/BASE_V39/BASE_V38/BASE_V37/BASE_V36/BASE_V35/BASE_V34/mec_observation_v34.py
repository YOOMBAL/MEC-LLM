"""
mec_observation_v34.py — MEC-LLM V34 : Observation et perception
=================================================================
Enregistre les observations reçues avec leur date logique.
Ne transforme jamais une hypothèse en fait confirmé.
"""
from __future__ import annotations

from typing import Any


def enregistrer_observation(obs: dict[str, Any], origine: str = "environnement") -> dict[str, Any]:
    return {
        "nature": "OBSERVATION",
        "origine": origine,
        "temps": obs.get("temps", 0),
        "contenu": dict(obs),
        "incertitude": 0.0 if obs.get("actions_disponibles") is not None else 1.0,
    }


def detecter_contradiction_obs(obs1: dict[str, Any], obs2: dict[str, Any]) -> bool:
    if obs1.get("temps") != obs2.get("temps"):
        return False
    return (
        obs1.get("budget_restant") != obs2.get("budget_restant")
        or obs1.get("progres") != obs2.get("progres")
    )
