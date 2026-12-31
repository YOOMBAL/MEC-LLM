"""
mec_regles_linguistiques_v50.py — MEC-LLM V50 : M05 Règles linguistiques FR
============================================================================
Induit des règles morphologiques (pluriel) avec gestion explicite des exceptions.
"""
from __future__ import annotations

from typing import Any

EXCEPTIONS_AL = {"bal": "bals", "carnaval": "carnavals", "festival": "festivals"}


def pluriel_fr(mot: str) -> dict[str, Any]:
    m = mot.strip().lower()
    if m in EXCEPTIONS_AL:
        return {"mot": mot, "pluriel": EXCEPTIONS_AL[m], "regle": "EXCEPTION_AL", "exception": True}
    if m.endswith(("s", "x", "z")):
        return {"mot": mot, "pluriel": m, "regle": "INVARIABLE", "exception": False}
    if m.endswith("al"):
        return {"mot": mot, "pluriel": m[:-2] + "aux", "regle": "AL_AUX", "exception": False}
    return {"mot": mot, "pluriel": m + "s", "regle": "AJOUT_S", "exception": False}
