"""
mec_revision_memoire_v36.py — MEC-LLM V36 : Révision traçable et propagation
=============================================================================
Marque une connaissance comme obsolète/révisée, conserve son historique et
marque les déductions dépendantes comme A_REVERIFIER sans toucher aux
connaissances indépendantes.
"""
from __future__ import annotations

from typing import Any

from mec_memoire_cumulative_v36 import MemoireCumulativeV36


def reviser_connaissance(
    memoire: MemoireCumulativeV36,
    kid: str,
    nouveau_statut: str,
    raison: str,
) -> dict[str, Any]:
    k = memoire.connaissances[kid]
    ancien = k["statut"]
    k["statut"] = nouveau_statut
    k["obsolete"] = True
    k["historique"].append({"action": "REVISION", "ancien": ancien, "nouveau": nouveau_statut, "raison": raison})

    impactes: list[str] = []
    for autre in memoire.connaissances.values():
        if kid in autre.get("dependances", []):
            autre["statut"] = "A_REVERIFIER"
            autre["historique"].append({"action": "DEPENDANCE_REVISEE", "source": kid})
            impactes.append(autre["id"])

    return {"id_revise": kid, "ancien_statut": ancien, "nouveau_statut": nouveau_statut, "impactes": impactes}
