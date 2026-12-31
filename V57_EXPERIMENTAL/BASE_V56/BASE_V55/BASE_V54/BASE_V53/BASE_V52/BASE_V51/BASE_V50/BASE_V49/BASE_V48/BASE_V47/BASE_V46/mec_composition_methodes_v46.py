"""
mec_composition_methodes_v46.py — MEC-LLM V46 : Composition de méthodes
========================================================================
"""
from __future__ import annotations

from typing import Any


def composer_methodes(m1: dict[str, Any], m2: dict[str, Any]) -> dict[str, Any]:
    etapes = list(m1.get("etapes", [])) + [e for e in m2.get("etapes", []) if e not in m1.get("etapes", [])]
    preconds = sorted(set(m1.get("preconditions", [])) | set(m2.get("preconditions", [])))
    return {
        "id": f"{m1['id']}+{m2['id']}",
        "etapes": etapes,
        "preconditions": preconds,
        "statut": "METHODE_CANDIDATE",
        "composee": True,
    }
