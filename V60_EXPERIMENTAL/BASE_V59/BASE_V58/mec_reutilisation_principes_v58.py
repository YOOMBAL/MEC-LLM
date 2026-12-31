"""
M11 — mec_reutilisation_principes_v58.py
Réutilisation d'un principe mémorisé sur de nouvelles entrées.
"""
from __future__ import annotations


def reutiliser_principe(principe: dict, x: float) -> dict:
    f = principe.get("formule", "")
    if f == "y = x^2":
        return {"ok": True, "y": x * x, "principe_id": principe["id"]}
    return {"ok": False, "y": None, "principe_id": principe.get("id")}
