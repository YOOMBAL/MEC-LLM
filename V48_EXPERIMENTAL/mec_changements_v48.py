"""
mec_changements_v48.py — MEC-LLM V48 : M07 Détection des changements & événements
==================================================================================
Distingue une absence temporaire d'observation d'une disparition réelle.
"""
from __future__ import annotations

from typing import Any


def detecter_changements(etat_t1: dict[str, Any], etat_t2: dict[str, Any], disparition_confirmee: bool = False) -> dict[str, Any]:
    apparus = sorted(set(etat_t2) - set(etat_t1))
    absents = sorted(set(etat_t1) - set(etat_t2))
    modifies = sorted(k for k in set(etat_t1) & set(etat_t2) if etat_t1[k] != etat_t2[k])
    return {
        "apparus": apparus,
        "modifies": modifies,
        "absents_temporaires": [] if disparition_confirmee else absents,
        "disparus_confirmes": absents if disparition_confirmee else [],
    }
