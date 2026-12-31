"""
M08 — mec_limites_regles_v58.py
Identification explicite du domaine de validité et des exceptions.
"""
from __future__ import annotations


def determiner_domaine_validite(points: list[tuple[float, float]], fn_hyp) -> dict:
    valides = [x for x, y in points if abs(fn_hyp(x) - y) < 1e-6]
    exceptions = [x for x, y in points if abs(fn_hyp(x) - y) >= 1e-6]
    return {
        "x_min": min(valides) if valides else None,
        "x_max": max(valides) if valides else None,
        "exceptions": exceptions,
        "universelle": len(exceptions) == 0 and len(valides) >= 3,
    }
