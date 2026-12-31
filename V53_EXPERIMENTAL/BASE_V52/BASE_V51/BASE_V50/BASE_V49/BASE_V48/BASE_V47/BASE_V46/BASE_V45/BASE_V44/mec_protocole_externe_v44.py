"""
mec_protocole_externe_v44.py — MEC-LLM V44 : Protocole externe (tiers humain)
==============================================================================
"""
from __future__ import annotations

from typing import Any


def etat_evaluation_externe() -> dict[str, Any]:
    return {"statut": "NON_REALISE_PROTOCOLE_PREPARE", "tiers_humain_implique": False}
