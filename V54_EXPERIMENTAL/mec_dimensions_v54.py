"""
M05 — mec_dimensions_v54.py
Composition des unités et dimensions (vitesse = distance/temps, surface = L*L, incompatibilités).
"""
from __future__ import annotations


def combiner_dimensions(dim_a: str, dim_b: str, operateur: str) -> dict:
    if operateur == "+":
        if dim_a != dim_b:
            return {"ok": False, "motif": f"Addition interdite entre {dim_a} et {dim_b}", "dimension": None}
        return {"ok": True, "dimension": dim_a}
    if operateur == "*":
        if dim_a == "LONGUEUR" and dim_b == "LONGUEUR":
            return {"ok": True, "dimension": "SURFACE"}
        if dim_a == "SURFACE" and dim_b == "LONGUEUR":
            return {"ok": True, "dimension": "VOLUME"}
        return {"ok": True, "dimension": f"{dim_a}*{dim_b}"}
    if operateur == "/":
        if dim_a == "LONGUEUR" and dim_b == "TEMPS":
            return {"ok": True, "dimension": "VITESSE"}
        return {"ok": True, "dimension": f"{dim_a}/{dim_b}"}
    return {"ok": False, "motif": "Opérateur inconnu", "dimension": None}
