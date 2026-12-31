"""
mec_oubli_controle_v36.py — MEC-LLM V36 : Oubli contrôlé et restauration
=========================================================================
Aucune suppression définitive : archivage journalisé et restaurable.
"""
from __future__ import annotations

from typing import Any

from mec_memoire_cumulative_v36 import MemoireCumulativeV36


def archiver_connaissance(memoire: MemoireCumulativeV36, kid: str, raison: str) -> dict[str, Any]:
    k = memoire.connaissances[kid]
    k["archivee"] = True
    k["historique"].append({"action": "ARCHIVAGE", "raison": raison})
    return {"id": kid, "archivee": True, "restaurable": True}


def restaurer_connaissance(memoire: MemoireCumulativeV36, kid: str) -> dict[str, Any]:
    k = memoire.connaissances[kid]
    k["archivee"] = False
    k["historique"].append({"action": "RESTAURATION"})
    return {"id": kid, "archivee": False}
