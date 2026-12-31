"""
mec_explication_v37.py — MEC-LLM V37 : Explication et justification
====================================================================
Formate une justification vérifiable sans inventer de preuves.
"""
from __future__ import annotations

from typing import Any


def construire_explication(reponse: dict[str, Any]) -> dict[str, Any]:
    a_sources = bool(reponse.get("sources"))
    return {
        "concept": reponse.get("concept"),
        "propriete": reponse.get("propriete"),
        "statut": reponse.get("statut"),
        "valeur": reponse.get("valeur"),
        "sources": reponse.get("sources", []),
        "justifiee": a_sources or reponse.get("statut") in ("INCONNU", "AMBIGU", "BLOQUE_EXCEPTION"),
    }
