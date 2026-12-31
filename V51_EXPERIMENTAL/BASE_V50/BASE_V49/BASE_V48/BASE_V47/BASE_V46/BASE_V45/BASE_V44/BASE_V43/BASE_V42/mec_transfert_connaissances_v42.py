"""
mec_transfert_connaissances_v42.py — MEC-LLM V42 : Transfert conditionnel
==========================================================================
Refuse d'appliquer automatiquement une règle d'un domaine à un autre si leurs
conditions structurelles diffèrent (ex: moteur électrique vs moteur thermique).
"""
from __future__ import annotations

from typing import Any


def evaluer_transfert(conditions_regle: set[str], proprietes_cible: set[str]) -> dict[str, Any]:
    manquantes = sorted(conditions_regle - proprietes_cible)
    if manquantes:
        return {"transfert_autorise": False, "statut": "REFUSE", "conditions_manquantes": manquantes}
    return {"transfert_autorise": True, "statut": "AUTORISE", "conditions_manquantes": []}
