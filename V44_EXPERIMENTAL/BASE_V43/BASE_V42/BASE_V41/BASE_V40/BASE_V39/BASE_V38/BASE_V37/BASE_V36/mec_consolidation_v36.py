"""
mec_consolidation_v36.py — MEC-LLM V36 : Consolidation des connaissances
=========================================================================
Regroupe les connaissances compatibles sans jamais promouvoir une hypothèse
en vérité par simple répétition.
"""
from __future__ import annotations

from typing import Any

from mec_memoire_cumulative_v36 import MemoireCumulativeV36


def consolider(memoire: MemoireCumulativeV36) -> dict[str, Any]:
    actives = [k for k in memoire.connaissances.values() if not k["archivee"]]
    hypotheses = [k["id"] for k in actives if k["statut"] == "HYPOTHESE"]
    regles = [k["id"] for k in actives if k["statut"] == "REGLE_PERIMETRE"]
    observations = [k["id"] for k in actives if k["statut"] == "OBSERVATION"]
    return {
        "total_actives": len(actives),
        "observations": len(observations),
        "hypotheses": len(hypotheses),
        "regles_perimetre": len(regles),
        "promotions_par_repetition": 0,
    }
