"""
mec_sources_connaissances_v42.py — MEC-LLM V42 : Sources & conflits
====================================================================
Compare les sources sur une même clé sans privilégier automatiquement la fréquence.
"""
from __future__ import annotations

from typing import Any


def comparer_sources(entrees: list[dict[str, Any]]) -> dict[str, Any]:
    valeurs = {e["valeur"] for e in entrees}
    if len(valeurs) <= 1:
        return {"statut": "ACCORD", "nb_sources": len(entrees), "divergences": []}
    return {"statut": "CONFLIT", "nb_sources": len(entrees), "divergences": sorted(str(v) for v in valeurs)}
