"""
mec_analyse_structures_v44.py — MEC-LLM V44 : Dossier de preuve structurel
===========================================================================
"""
from __future__ import annotations

from typing import Any


def construire_dossier_preuve(dom_a: str, dom_b: str, communs: list[str], contre_exemples: list[str]) -> dict[str, Any]:
    if contre_exemples:
        statut = "RELATION_REFUTEE" if not communs else "ANALOGIE_PARTIELLE"
    elif len(communs) >= 2:
        statut = "RELATION_JUSTIFIEE"
    else:
        statut = "INFORMATIONS_INSUFFISANTES"
    return {"domaine_a": dom_a, "domaine_b": dom_b, "communs": communs, "contre_exemples": contre_exemples, "statut": statut}
