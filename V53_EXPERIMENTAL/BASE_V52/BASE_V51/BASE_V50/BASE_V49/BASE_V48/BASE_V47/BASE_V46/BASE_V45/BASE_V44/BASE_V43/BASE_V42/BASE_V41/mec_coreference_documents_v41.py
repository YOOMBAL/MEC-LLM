"""
mec_coreference_documents_v41.py — MEC-LLM V41 : Coréférence inter-phrases
===========================================================================
Résout "cette dernière" / "ce dernier" ou signale AMBIGU si plusieurs candidats.
"""
from __future__ import annotations

from typing import Any


def resoudre_anaphore(expression: str, entites_ordonnees: list[str]) -> dict[str, Any]:
    e = expression.strip().lower()
    if not entites_ordonnees:
        return {"expression": expression, "statut": "INCONNU", "referent": None}
    if e in ("cette dernière", "cette derniere", "ce dernier"):
        return {"expression": expression, "statut": "RESOLU", "referent": entites_ordonnees[-1]}
    if e in ("le premier", "la première", "la premiere"):
        return {"expression": expression, "statut": "RESOLU", "referent": entites_ordonnees[0]}
    if len(entites_ordonnees) > 1:
        return {"expression": expression, "statut": "AMBIGU", "referent": None, "candidats": list(entites_ordonnees)}
    return {"expression": expression, "statut": "RESOLU", "referent": entites_ordonnees[0]}
