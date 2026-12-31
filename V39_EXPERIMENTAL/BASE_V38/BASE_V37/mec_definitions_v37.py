"""
mec_definitions_v37.py — MEC-LLM V37 : Définitions et connaissances
====================================================================
Détecte définitions incomplètes, contradictoires et conserve les sources.
"""
from __future__ import annotations

from typing import Any


def evaluer_definition(terme: str, definition: str, source: str) -> dict[str, Any]:
    d = definition.strip()
    incomplet = len(d.split()) < 3 or not terme.strip() or not source.strip()
    return {
        "terme": terme.strip().upper(),
        "definition": d,
        "source": source,
        "statut": "INCOMPLETE" if incomplet else "DOCUMENTEE",
    }


def comparer_definitions(def1: dict[str, Any], def2: dict[str, Any]) -> str:
    if def1["terme"] != def2["terme"]:
        return "TERMES_DIFFERENTS"
    if def1["definition"].lower() == def2["definition"].lower():
        return "EQUIVALENTES"
    return "DIVERGENTES"
