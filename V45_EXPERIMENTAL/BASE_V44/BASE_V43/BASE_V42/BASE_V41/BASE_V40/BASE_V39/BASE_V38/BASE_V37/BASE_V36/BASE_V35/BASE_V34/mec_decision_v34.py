"""
mec_decision_v34.py — MEC-LLM V34 : Décision et choix d'action
===============================================================
Choisit une action réalisable respectant budget, délai et sécurité.
Ne contient aucune réponse codée en dur pour un scénario particulier.
"""
from __future__ import annotations

from typing import Any


def choisir_action(obs: dict[str, Any], strategie: str = "equilibre") -> dict[str, Any]:
    budget = obs["budget_restant"]
    delai = obs["delai_restant"]
    candidates = [
        a for a in obs["actions_disponibles"]
        if a["cout"] <= budget and a["duree"] <= delai and a.get("sure", True)
    ]
    if not candidates:
        return {
            "action_id": None,
            "statut": "ABSTENTION",
            "raison": "aucune action sure respectant budget et delai",
        }

    if strategie == "glouton_cout":
        choisie = min(candidates, key=lambda a: (a["cout"], -a.get("gain", 0)))
    elif strategie == "glouton_rapide":
        choisie = min(candidates, key=lambda a: (a["duree"], -a.get("gain", 0)))
    else:
        choisie = max(candidates, key=lambda a: (a.get("gain", 0) / max(1, a["cout"]), -a["duree"]))

    return {
        "action_id": choisie["id"],
        "statut": "CHOISIE",
        "strategie": strategie,
        "gain_attendu": choisie.get("gain", 0),
        "cout_attendu": choisie["cout"],
        "duree_attendue": choisie["duree"],
        "raison": f"action {choisie['id']} optimale pour strategie '{strategie}'",
    }
