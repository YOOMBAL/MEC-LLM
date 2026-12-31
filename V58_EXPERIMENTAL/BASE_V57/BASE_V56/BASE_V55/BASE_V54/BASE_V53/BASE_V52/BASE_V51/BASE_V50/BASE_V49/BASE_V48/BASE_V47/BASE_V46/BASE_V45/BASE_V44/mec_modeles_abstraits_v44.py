"""
mec_modeles_abstraits_v44.py — MEC-LLM V44 : Modèles abstraits communs
=======================================================================
"""
from __future__ import annotations

from typing import Any


def construire_modele_abstrait(mid: str, domaines: list[str], composants_communs: list[str], limites: list[str]) -> dict[str, Any]:
    return {
        "id": mid,
        "domaines": list(domaines),
        "composants_communs": list(composants_communs),
        "limites": list(limites),
        "statut": "PROVISOIRE" if composants_communs else "INCOMPLET",
    }
