"""
mec_fusion_sources_v48.py — MEC-LLM V48 : M08 Fusion de plusieurs sources
==========================================================================
"""
from __future__ import annotations

from typing import Any


def fusionner_sources(obs: list[dict[str, Any]]) -> dict[str, Any]:
    valeurs = {o["valeur"] for o in obs}
    if not valeurs:
        return {"statut": "INCONNU", "valeur": None, "sources": []}
    if len(valeurs) == 1:
        return {"statut": "CONFIRME", "valeur": obs[0]["valeur"], "sources": [o["source"] for o in obs]}
    return {"statut": "CONTRADICTOIRE", "valeur": None, "sources": [o["source"] for o in obs], "valeurs": sorted(str(v) for v in valeurs)}
