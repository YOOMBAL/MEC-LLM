"""
mec_decouverte_structures_v45.py — MEC-LLM V45 : Découverte de structures communes
===================================================================================
Extrait les rôles communs à plusieurs situations concrètes sans imposer de
structure si l'intersection est vide ou insuffisante.
"""
from __future__ import annotations

from typing import Any


def decouvrir_structure(situations: list[dict[str, Any]]) -> dict[str, Any]:
    if len(situations) < 2:
        return {"statut": "INSUFFISANT", "roles_communs": []}
    ensembles = [set(s.get("roles", [])) for s in situations]
    communs = sorted(set.intersection(*ensembles))
    if len(communs) < 2:
        return {"statut": "AUCUNE_STRUCTURE_COMMUNE", "roles_communs": communs}
    return {
        "statut": "STRUCTURE_CANDIDATE",
        "nb_situations": len(situations),
        "roles_communs": communs,
        "domaines": [s.get("domaine", "inconnu") for s in situations],
    }
