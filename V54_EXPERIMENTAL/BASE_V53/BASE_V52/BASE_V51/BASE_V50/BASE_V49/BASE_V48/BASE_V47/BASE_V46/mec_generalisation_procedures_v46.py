"""
mec_generalisation_procedures_v46.py — MEC-LLM V46 : Généralisation
====================================================================
"""
from __future__ import annotations

from typing import Any


def evaluer_generalisation(attendus: list[Any], obtenus: list[Any]) -> dict[str, Any]:
    ok = sum(1 for a, b in zip(attendus, obtenus) if a == b)
    return {"ok": ok, "total": len(attendus), "taux": round(ok / len(attendus), 4) if attendus else 0.0}
