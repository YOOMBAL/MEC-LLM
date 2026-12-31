"""
mec_decouverte_methodes_v46.py — MEC-LLM V46 : Découverte à partir d'exemples
==============================================================================
Identifie la séquence d'étapes commune à plusieurs exemples résolus.
"""
from __future__ import annotations

from typing import Any


def decouvrir_methode_commune(exemples: list[dict[str, Any]]) -> dict[str, Any]:
    if len(exemples) < 2:
        return {"statut": "METHODE_INSUFFISAMMENT_DOCUMENTEE", "etapes_communes": []}
    ensembles = [set(e.get("etapes", [])) for e in exemples]
    communes = [e for e in exemples[0].get("etapes", []) if all(e in s for s in ensembles)]
    if not communes:
        return {"statut": "METHODE_INSUFFISAMMENT_DOCUMENTEE", "etapes_communes": []}
    return {"statut": "METHODE_CANDIDATE", "etapes_communes": communes, "nb_exemples": len(exemples)}
