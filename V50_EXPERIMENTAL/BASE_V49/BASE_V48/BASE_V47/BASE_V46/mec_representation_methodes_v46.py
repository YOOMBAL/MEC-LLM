"""
mec_representation_methodes_v46.py — MEC-LLM V46 : Représentation des méthodes
===============================================================================
"""
from __future__ import annotations

from typing import Any

STATUTS_METHODES = frozenset({
    "METHODE_OBSERVEE", "METHODE_EXTRAITE", "METHODE_CANDIDATE",
    "METHODE_APPRENTIE", "METHODE_TESTEE", "METHODE_VALIDEE_DANS_UN_PERIMETRE",
    "METHODE_REFUTEE", "METHODE_INSUFFISAMMENT_DOCUMENTEE",
})


def creer_methode(
    mid: str,
    nom: str,
    etapes: list[str],
    preconditions: list[str] | None = None,
    domaines: list[str] | None = None,
    provenance: str = "observation",
) -> dict[str, Any]:
    return {
        "id": mid,
        "nom": nom,
        "etapes": list(etapes),
        "preconditions": list(preconditions or []),
        "domaines": list(domaines or []),
        "provenance": provenance,
        "statut": "METHODE_CANDIDATE",
        "historique": [],
    }
