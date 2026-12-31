"""
mec_optimisation_v33.py — MEC-LLM V33 : Optimisation et arbitrage
==================================================================
Choisit le meilleur plan VALIDE selon une fonction de compromis explicite
(coût, délai, sécurité). Retourne INSOLUBLE si aucun plan ne respecte
toutes les contraintes.
"""
from __future__ import annotations

from typing import Any

from mec_planification_v33 import evaluer_plan


def choisir_meilleur_plan(
    plans: list[dict[str, Any]],
    budget_max: int,
    delai_max: int,
    contraintes_obligatoires: list[str] | None = None,
    priorite: str = "equilibre",
) -> dict[str, Any]:
    evals = [evaluer_plan(p, budget_max, delai_max, contraintes_obligatoires) for p in plans]
    valides = [e for e in evals if e["valide"]]
    rejetes = [e for e in evals if not e["valide"]]

    if not valides:
        return {
            "statut": "INSOLUBLE",
            "plan_choisi": None,
            "valides": [],
            "rejetes": rejetes,
            "justification": "aucun plan ne respecte toutes les contraintes obligatoires",
        }

    def score(e: dict[str, Any]) -> tuple:
        if priorite == "delai":
            return (e["delai"], e["cout"], -e["securite"])
        if priorite == "cout":
            return (e["cout"], e["delai"], -e["securite"])
        if priorite == "securite":
            return (-e["securite"], e["delai"], e["cout"])
        return (e["cout"] + e["delai"] * 10 - e["securite"] * 50, e["delai"], e["cout"])

    gagnant = min(valides, key=score)
    return {
        "statut": "PLAN_RETENU",
        "plan_choisi": gagnant["plan_id"],
        "sha256_plan": gagnant["sha256_plan"],
        "priorite": priorite,
        "valides": [v["plan_id"] for v in valides],
        "rejetes": rejetes,
        "justification": f"plan {gagnant['plan_id']} optimal pour priorite '{priorite}'",
    }
