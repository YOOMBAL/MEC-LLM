"""
M06 — mec_coreference_v54.py
Résolution prudente de coréférence multi-phrases (abstention si ambiguë).
"""
from __future__ import annotations


def resoudre_coreference(entites: list[str], pronom: str) -> dict:
    p = (pronom or "").lower()
    if not entites:
        return {"statut": "INDETERMINE", "referent": None, "ambigu": True}
    if len(entites) == 1:
        return {"statut": "RESOLU", "referent": entites[0], "ambigu": False}
    if p in ("ils", "elles"):
        return {"statut": "COLLECTIF", "referent": list(entites), "ambigu": False}
    # Plusieurs entités singulières -> ambiguïté explicite
    return {"statut": "AMBIGU", "referent": None, "candidats": list(entites), "ambigu": True}
