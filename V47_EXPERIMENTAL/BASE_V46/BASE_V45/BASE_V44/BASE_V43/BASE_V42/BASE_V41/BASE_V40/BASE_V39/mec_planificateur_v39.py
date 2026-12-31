"""
mec_planificateur_v39.py — MEC-LLM V39 : Planificateur de tâches
=================================================================
Construit, compare et révise des plans en respectant contraintes et ressources.
"""
from __future__ import annotations

from typing import Any


def planifier(
    objectif: str,
    etapes_candidates: list[dict[str, Any]],
    contraintes: list[str],
    ressources: set[str],
) -> dict[str, Any]:
    plan_retenu: list[dict[str, Any]] = []
    etapes_rejetees: list[dict[str, Any]] = []

    for etape in etapes_candidates:
        req_res = set(etape.get("ressources", []))
        interdit = any(c in etape.get("tags", []) for c in contraintes if c.startswith("interdit:"))
        if interdit:
            etapes_rejetees.append({"etape": etape["nom"], "raison": "contrainte_interdite"})
        elif not req_res.issubset(ressources):
            etapes_rejetees.append({"etape": etape["nom"], "raison": f"ressource_manquante:{sorted(req_res - ressources)}"})
        else:
            plan_retenu.append(etape)

    # Ordonnancement par coût croissant
    plan_retenu.sort(key=lambda e: e.get("cout", 1))
    return {
        "objectif": objectif,
        "statut": "PLANIFIE" if plan_retenu else "IMPOSSIBLE",
        "plan": plan_retenu,
        "rejetees": etapes_rejetees,
        "cout_total": sum(e.get("cout", 1) for e in plan_retenu),
    }


def reviser_plan(
    plan_actuel: dict[str, Any],
    ressource_indisponible: str,
    alternatives: list[dict[str, Any]],
    contraintes: list[str],
    ressources: set[str],
) -> dict[str, Any]:
    ressources_maj = {r for r in ressources if r != ressource_indisponible}
    toutes = [e for e in plan_actuel.get("plan", []) if ressource_indisponible not in e.get("ressources", [])] + alternatives
    nouveau = planifier(plan_actuel["objectif"], toutes, contraintes, ressources_maj)
    nouveau["revise"] = True
    nouveau["cause_revision"] = f"indisponible:{ressource_indisponible}"
    return nouveau
