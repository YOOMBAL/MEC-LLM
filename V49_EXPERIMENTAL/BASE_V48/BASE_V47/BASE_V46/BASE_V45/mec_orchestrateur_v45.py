"""
mec_orchestrateur_v45.py — MEC-LLM V45 : Orchestrateur intégré
===============================================================
"""
from __future__ import annotations

from typing import Any

from mec_decouverte_structures_v45 import decouvrir_structure
from mec_estimateur_contextuel_v45 import estimer_contexte
from mec_transfert_abstrait_v45 import evaluer_transfert_abstrait


def executer_pipeline_v45(
    features: dict[str, float],
    situations: list[dict[str, Any]],
    roles_cible: set[str],
    contre_exemples: list[str] | None = None,
) -> dict[str, Any]:
    est = estimer_contexte(features)
    st = decouvrir_structure(situations)
    tr = evaluer_transfert_abstrait(set(st.get("roles_communs", [])), roles_cible, contre_exemples)
    return {"estimation": est, "structure": st, "transfert": tr}
