"""
mec_transfert_interdomaines_v44.py — MEC-LLM V44 : Transfert positif et négatif
================================================================================
"""
from __future__ import annotations

from typing import Any


def tester_transfert(conditions_requises: set[str], proprietes_cible: set[str]) -> dict[str, Any]:
    manquantes = sorted(conditions_requises - proprietes_cible)
    if manquantes:
        return {"autorise": False, "statut": "TRANSFERT_REFUSE", "raison": "ressemblance_insuffisante", "manquantes": manquantes}
    return {"autorise": True, "statut": "TRANSFERT_AUTORISE", "manquantes": []}
