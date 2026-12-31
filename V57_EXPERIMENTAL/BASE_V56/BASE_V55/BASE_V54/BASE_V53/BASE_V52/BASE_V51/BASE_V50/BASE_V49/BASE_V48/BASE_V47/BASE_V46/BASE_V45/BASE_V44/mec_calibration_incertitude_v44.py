"""
mec_calibration_incertitude_v44.py — MEC-LLM V44 : Calibration (Brier score)
=============================================================================
Calcule le Brier score sur des couples (confiance, succes_0_ou_1).
"""
from __future__ import annotations

from typing import Any


def calculer_brier(observations: list[tuple[float, int]]) -> dict[str, Any]:
    if not observations:
        return {"brier": None, "n": 0}
    brier = sum((p - y) ** 2 for p, y in observations) / len(observations)
    return {"brier": round(brier, 4), "n": len(observations)}
