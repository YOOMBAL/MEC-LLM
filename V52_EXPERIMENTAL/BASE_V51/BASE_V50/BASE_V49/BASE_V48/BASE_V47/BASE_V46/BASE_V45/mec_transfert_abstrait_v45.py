"""
mec_transfert_abstrait_v45.py — MEC-LLM V45 : Généralisation & transfert abstrait
==================================================================================
Classe chaque transfert en : TRANSFERT_JUSTIFIE, TRANSFERT_CONDITIONNEL,
TRANSFERT_INSUFFISANT ou TRANSFERT_REFUSE.
"""
from __future__ import annotations

from typing import Any


def evaluer_transfert_abstrait(
    structure_modele: set[str],
    roles_cible: set[str],
    contre_exemples: list[str] | None = None,
) -> dict[str, Any]:
    ce = contre_exemples or []
    manquants = sorted(structure_modele - roles_cible)
    communs = sorted(structure_modele & roles_cible)
    if ce:
        return {"statut": "TRANSFERT_REFUSE", "communs": communs, "manquants": manquants, "contre_exemples": ce}
    if not communs:
        return {"statut": "TRANSFERT_REFUSE", "communs": [], "manquants": manquants, "contre_exemples": []}
    if not manquants:
        return {"statut": "TRANSFERT_JUSTIFIE", "communs": communs, "manquants": [], "contre_exemples": []}
    if len(communs) >= len(manquants):
        return {"statut": "TRANSFERT_CONDITIONNEL", "communs": communs, "manquants": manquants, "contre_exemples": []}
    return {"statut": "TRANSFERT_INSUFFISANT", "communs": communs, "manquants": manquants, "contre_exemples": []}
