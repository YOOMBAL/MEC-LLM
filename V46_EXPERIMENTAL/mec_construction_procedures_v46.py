"""
mec_construction_procedures_v46.py — MEC-LLM V46 : Construction de procédures
==============================================================================
"""
from __future__ import annotations

from typing import Any


def construire_procedure(pid: str, etapes: list[str], preconditions: list[str], sources: list[str]) -> dict[str, Any]:
    return {
        "id": pid,
        "etapes": list(etapes),
        "preconditions": list(preconditions),
        "sources": list(sources),
        "statut": "CANDIDATE",
    }
