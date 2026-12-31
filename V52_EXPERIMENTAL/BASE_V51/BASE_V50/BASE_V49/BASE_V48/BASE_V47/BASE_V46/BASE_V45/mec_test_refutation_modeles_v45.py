"""
mec_test_refutation_modeles_v45.py — MEC-LLM V45 : Expérimentation & réfutation
================================================================================
"""
from __future__ import annotations

from typing import Any


def tester_refutation(prediction: Any, observations_test: list[Any]) -> dict[str, Any]:
    contradictions = [o for o in observations_test if o != prediction]
    if contradictions:
        return {"statut": "REFUTE", "nb_contradictions": len(contradictions), "contradictions": contradictions}
    return {"statut": "ABSENCE_DE_CONTRADICTION", "nb_contradictions": 0, "contradictions": []}
