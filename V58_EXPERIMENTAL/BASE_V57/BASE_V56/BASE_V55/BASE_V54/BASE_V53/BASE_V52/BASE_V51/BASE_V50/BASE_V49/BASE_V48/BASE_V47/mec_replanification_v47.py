"""
mec_replanification_v47.py — MEC-LLM V47 : M08 Révision & replanification locale
=================================================================================
"""
from __future__ import annotations

from typing import Any


def replanifier_localement(plan_initial: list[str], tache_bloquee: str, alternative: str | None) -> dict[str, Any]:
    if alternative is None:
        return {"statut": "MISSION_IMPOSSIBLE", "ancien_plan": list(plan_initial), "nouveau_plan": []}
    nouveau = [alternative if t == tache_bloquee else t for t in plan_initial]
    return {"statut": "REPLANIFIEE", "ancien_plan": list(plan_initial), "nouveau_plan": nouveau, "remplacement": (tache_bloquee, alternative)}
