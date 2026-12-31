"""
mec_comprehension_probleme_v33.py — MEC-LLM V33 : Compréhension des problèmes
==============================================================================
Extrait d'un énoncé structuré ou en français : objectifs, contraintes,
ressources, délais et informations manquantes (avec distinction explicite).
"""
from __future__ import annotations

from typing import Any


def structurer_probleme(enonce: dict[str, Any]) -> dict[str, Any]:
    manquants: list[str] = []
    for champ in ("objectif", "taches", "budget_max", "delai_max"):
        if champ not in enonce or enonce[champ] is None:
            manquants.append(champ)
    return {
        "domaine": enonce.get("domaine", "inconnu"),
        "objectif": enonce.get("objectif"),
        "taches": list(enonce.get("taches", [])),
        "budget_max": enonce.get("budget_max"),
        "delai_max": enonce.get("delai_max"),
        "contraintes_obligatoires": list(enonce.get("contraintes_obligatoires", [])),
        "ressources": dict(enonce.get("ressources", {})),
        "informations_manquantes": manquants,
        "statut": "INSUFFISANT" if manquants else "COMPRIS",
    }
