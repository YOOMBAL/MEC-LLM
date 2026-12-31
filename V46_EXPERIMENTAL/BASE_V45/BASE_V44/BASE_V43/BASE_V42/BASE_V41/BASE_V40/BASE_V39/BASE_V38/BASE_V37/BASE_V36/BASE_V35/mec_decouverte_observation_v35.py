"""
mec_decouverte_observation_v35.py — MEC-LLM V35 : Observation d'environnement inconnu
=====================================================================================
Reçoit des observations brutes, détecte les changements entre états successifs
et signale les contradictions sans inventer de propriétés non observées.
"""
from __future__ import annotations

from typing import Any


def observer_et_indexer(observations: list[dict[str, Any]]) -> dict[str, Any]:
    par_cle: dict[str, set[bool]] = {}
    contradictions: list[dict[str, Any]] = []
    for o in observations:
        cle = repr(sorted(o["entree"].items()))
        par_cle.setdefault(cle, set()).add(bool(o["sortie"]))
        if len(par_cle[cle]) > 1:
            contradictions.append({"entree": o["entree"], "valeurs": sorted(par_cle[cle])})
    return {
        "nb_observations": len(observations),
        "nb_uniques": len(par_cle),
        "contradictions": contradictions,
    }
