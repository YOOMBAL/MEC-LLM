"""
mec_verification_plan_v33.py — MEC-LLM V33 : Vérification indépendante
=======================================================================
Vérifie indépendamment d'un planificateur que :
  - les dépendances sont respectées dans l'ordre d'exécution ;
  - aucune ressource ne dépasse le budget ;
  - le délai reste dans la limite autorisée.
"""
from __future__ import annotations

from typing import Any


def verifier_ordre_dependances(ordre: list[str], taches: list[dict[str, Any]]) -> bool:
    pos = {tid: i for i, tid in enumerate(ordre)}
    for t in taches:
        if t["id"] not in pos:
            return False
        for dep in t.get("dependances", []):
            if dep not in pos or pos[dep] >= pos[t["id"]]:
                return False
    return True


def verifier_faisabilite(plan: dict[str, Any], budget_max: int, delai_max: int) -> bool:
    return plan["cout"] <= budget_max and plan["delai"] <= delai_max
