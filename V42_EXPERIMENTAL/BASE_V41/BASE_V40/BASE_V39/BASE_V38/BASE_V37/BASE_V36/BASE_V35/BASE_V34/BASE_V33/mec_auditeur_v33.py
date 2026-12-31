"""
mec_auditeur_v33.py — MEC-LLM V33 : Auditeur indépendant
=========================================================
Vérifie l'intégrité SHA-256 des plans évalués et qu'aucun plan invalide
n'est retenu comme gagnant.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any


def auditer_evaluation_plan(eval_plan: dict[str, Any]) -> bool:
    sans_sha = {k: v for k, v in eval_plan.items() if k != "sha256_plan"}
    calc = hashlib.sha256(
        json.dumps(sans_sha, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()
    return calc == eval_plan.get("sha256_plan")


def auditer_decision(decision: dict[str, Any], plans: list[dict[str, Any]], budget_max: int, delai_max: int) -> bool:
    if decision["statut"] == "INSOLUBLE":
        return decision["plan_choisi"] is None
    choisi = next((p for p in plans if p["id"] == decision["plan_choisi"]), None)
    if choisi is None:
        return False
    return choisi["cout"] <= budget_max and choisi["delai"] <= delai_max
