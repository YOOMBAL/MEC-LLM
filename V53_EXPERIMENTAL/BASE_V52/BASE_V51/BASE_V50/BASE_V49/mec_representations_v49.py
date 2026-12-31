"""
mec_representations_v49.py — MEC-LLM V49 : M08 Représentation & M09 Prédiction
===============================================================================
"""
from __future__ import annotations

from typing import Any


def predire_suivant_additif(dernier: float, pas: float | None) -> dict[str, Any]:
    if pas is None:
        return {"statut": "INCONNU", "prediction": None}
    return {"statut": "PREDIT", "prediction": round(dernier + pas, 4)}
