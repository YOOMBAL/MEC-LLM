"""
mec_execution_v34.py — MEC-LLM V34 : Exécution contrôlée
=========================================================
Soumet une action à l'environnement et distingue explicitement :
PROPOSEE, REFUSEE, ECHOUEE, EXECUTEE.
"""
from __future__ import annotations

from typing import Any

from mec_environnement_v34 import EnvironnementDynamiqueV34


def soumettre_action(env: EnvironnementDynamiqueV34, decision: dict[str, Any]) -> dict[str, Any]:
    if decision.get("statut") != "CHOISIE" or not decision.get("action_id"):
        return {"action_id": None, "statut": "NON_SOUMISE", "raison": decision.get("raison", "abstention")}
    res = env.executer_action(decision["action_id"])
    return res
