"""
mec_planification_v33.py — MEC-LLM V33 : Planification stratégique
===================================================================
Construit et évalue des plans candidats en scellant leur empreinte SHA-256.
Ne choisit jamais un plan violant une contrainte obligatoire.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any


def evaluer_plan(
    plan: dict[str, Any],
    budget_max: int,
    delai_max: int,
    contraintes_obligatoires: list[str] | None = None,
) -> dict[str, Any]:
    req = set(contraintes_obligatoires or [])
    respectees = set(plan.get("contraintes_respectees", []))
    violations: list[str] = []

    if plan["cout"] > budget_max:
        violations.append(f"cout {plan['cout']} > budget_max {budget_max}")
    if plan["delai"] > delai_max:
        violations.append(f"delai {plan['delai']} > delai_max {delai_max}")
    manquantes = sorted(req - respectees)
    if manquantes:
        violations.append(f"contraintes non respectees: {manquantes}")

    res = {
        "plan_id": plan["id"],
        "cout": plan["cout"],
        "delai": plan["delai"],
        "securite": plan.get("securite", 1.0),
        "valide": len(violations) == 0,
        "violations": violations,
    }
    res["sha256_plan"] = hashlib.sha256(
        json.dumps(res, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()
    return res
