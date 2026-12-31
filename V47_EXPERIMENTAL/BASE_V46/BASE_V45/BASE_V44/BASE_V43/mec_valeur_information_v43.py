"""
mec_valeur_information_v43.py — MEC-LLM V43 : Sélection par valeur de l'information
====================================================================================
Valeur nette estimée = Gain informationnel estimé - Coût d'acquisition.
"""
from __future__ import annotations

from typing import Any


def selectionner_meilleure(candidates: list[dict[str, Any]]) -> dict[str, Any] | None:
    if not candidates:
        return None
    for c in candidates:
        c["valeur_nette"] = round(float(c.get("gain", 0.0)) - float(c.get("cout", 0.0)), 4)
    return max(candidates, key=lambda c: c["valeur_nette"])
