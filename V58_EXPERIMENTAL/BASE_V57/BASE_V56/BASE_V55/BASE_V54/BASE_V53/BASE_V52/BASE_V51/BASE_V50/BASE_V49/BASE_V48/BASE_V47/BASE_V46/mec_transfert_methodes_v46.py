"""
mec_transfert_methodes_v46.py — MEC-LLM V46 : Transfert de méthodes
====================================================================
"""
from __future__ import annotations

from typing import Any


def evaluer_transfert_methode(preconds: set[str], cible: set[str], adaptations: list[str] | None = None) -> dict[str, Any]:
    manquantes = sorted(preconds - cible)
    if not manquantes and not adaptations:
        return {"statut": "TRANSFERT_METHODE_JUSTIFIE", "manquantes": []}
    if not manquantes and adaptations:
        return {"statut": "ADAPTATION_NECESSAIRE", "adaptations": list(adaptations)}
    return {"statut": "TRANSFERT_REFUSE", "manquantes": manquantes}
