"""
mec_adaptation_v33.py — MEC-LLM V33 : Gestion des imprévus et adaptation
=========================================================================
Ré-évalue les plans candidats lorsqu'un imprévu survient (panne, retard,
indisponibilité d'une ressource, nouvelle contrainte) en conservant
l'historique du plan précédent.
"""
from __future__ import annotations

from typing import Any

from mec_optimisation_v33 import choisir_meilleur_plan


def adapter_plan(
    plan_precedent_id: str,
    plans_disponibles: list[dict[str, Any]],
    imprevu: dict[str, Any],
    budget_max: int,
    delai_max: int,
    contraintes_obligatoires: list[str] | None = None,
    priorite: str = "equilibre",
) -> dict[str, Any]:
    """
    imprevu : {'type': 'indisponible'|'nouvelle_contrainte'|'budget_reduit', ...}
    """
    plans_filtres = list(plans_disponibles)
    contraintes = list(contraintes_obligatoires or [])
    b_max, d_max = budget_max, delai_max

    t = imprevu.get("type")
    if t == "indisponible":
        pid = imprevu["plan_id"]
        plans_filtres = [p for p in plans_filtres if p["id"] != pid]
    elif t == "nouvelle_contrainte":
        contraintes.append(imprevu["contrainte"])
    elif t == "budget_reduit":
        b_max = imprevu["nouveau_budget"]
    elif t == "delai_reduit":
        d_max = imprevu["nouveau_delai"]

    nouveau = choisir_meilleur_plan(plans_filtres, b_max, d_max, contraintes, priorite)
    return {
        "plan_precedent": plan_precedent_id,
        "imprevu": imprevu,
        "changement_plan": nouveau.get("plan_choisi") != plan_precedent_id,
        "nouveau_resultat": nouveau,
    }
