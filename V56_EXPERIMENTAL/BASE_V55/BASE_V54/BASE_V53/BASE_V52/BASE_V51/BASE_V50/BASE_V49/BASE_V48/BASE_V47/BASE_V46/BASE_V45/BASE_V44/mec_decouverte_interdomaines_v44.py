"""
mec_decouverte_interdomaines_v44.py — MEC-LLM V44 : Structures inter-domaines
================================================================================
Compare deux systèmes de deux domaines distincts par leurs rôles structurels
(entree, transformation, sortie, flux) sans confondre analogie et équivalence.
"""
from __future__ import annotations

from typing import Any


def decouvrir_structure_commune(
    domaine_a: str, roles_a: set[str],
    domaine_b: str, roles_b: set[str],
) -> dict[str, Any]:
    communs = sorted(roles_a & roles_b)
    diff_a = sorted(roles_a - roles_b)
    diff_b = sorted(roles_b - roles_a)
    if len(communs) >= 2:
        statut = "ANALOGIE_PARTIELLE"
    elif len(communs) == 1:
        statut = "RELATION_CANDIDATE"
    else:
        statut = "RELATION_REFUTEE"
    return {
        "domaine_a": domaine_a,
        "domaine_b": domaine_b,
        "elements_communs": communs,
        "differences_a": diff_a,
        "differences_b": diff_b,
        "equivalence": False,
        "statut": statut,
    }
