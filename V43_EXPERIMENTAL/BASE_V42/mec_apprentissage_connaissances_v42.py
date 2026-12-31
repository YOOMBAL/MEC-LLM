"""
mec_apprentissage_connaissances_v42.py — MEC-LLM V42 : Évolution traçable
==========================================================================
Ajoute ou révise une connaissance sans jamais effacer l'historique antérieur.
"""
from __future__ import annotations

from typing import Any

from mec_base_connaissances_v42 import BaseConnaissancesV42


def reviser_connaissance(base: BaseConnaissancesV42, niveau: str, cle: str, contenu: dict[str, Any]) -> dict[str, Any]:
    existant = base.obtenir(niveau, cle)
    action = "AJOUT" if existant is None else "REVISION"
    base.ajouter(niveau, cle, contenu)
    return {"action": action, "niveau": niveau, "cle": cle, "nb_versions_historiques": len(base.historique)}
