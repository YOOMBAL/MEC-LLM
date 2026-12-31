"""
mec_modeles_connaissances_v42.py — MEC-LLM V42 : Modèles explicatifs
=====================================================================
Combine des connaissances en un modèle explicatif traçable.
"""
from __future__ import annotations

from typing import Any


def construire_modele(nom: str, elements: list[str], relations: list[dict[str, Any]], limites: list[str] | None = None) -> dict[str, Any]:
    return {
        "nom": nom,
        "elements": list(elements),
        "relations": list(relations),
        "limites": list(limites or []),
        "statut": "COHERENT" if elements and relations else "INCOMPLET",
    }
