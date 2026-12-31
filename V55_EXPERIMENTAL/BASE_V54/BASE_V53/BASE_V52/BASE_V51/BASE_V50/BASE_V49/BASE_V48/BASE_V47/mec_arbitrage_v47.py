"""
mec_arbitrage_v47.py — MEC-LLM V47 : M10 Gestion des ressources & arbitrages
=============================================================================
Ne sacrifie JAMAIS une contrainte obligatoire pour améliorer un indicateur.
"""
from __future__ import annotations

from typing import Any


def arbitrer_options(options: list[dict[str, Any]]) -> dict[str, Any]:
    valides = [o for o in options if o.get("respecte_contraintes", False)]
    if not valides:
        return {"statut": "AUCUNE_OPTION_VALIDE", "option": None}
    meilleure = max(valides, key=lambda o: o.get("priorite", 0) - 0.1 * o.get("cout", 0))
    return {"statut": "OPTION_RETENUE", "option": meilleure}
