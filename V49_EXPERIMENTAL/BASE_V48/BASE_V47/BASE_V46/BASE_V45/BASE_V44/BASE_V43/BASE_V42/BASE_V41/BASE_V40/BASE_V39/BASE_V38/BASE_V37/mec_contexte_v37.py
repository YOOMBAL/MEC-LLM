"""
mec_contexte_v37.py — MEC-LLM V37 : Compréhension contextuelle
==============================================================
Désambiguïse un mot polysémique ou signale AMBIGU si le contexte ne tranche pas.
"""
from __future__ import annotations

import re
from typing import Any

INDICES = {
    "avocat": {
        "avocat_metier": {"tribunal", "juge", "procès", "proces", "client", "droit"},
        "avocat_fruit": {"salade", "fruit", "noyau", "manger", "mûr", "mur"},
    }
}


def resoudre_sens(mot: str, contexte: str) -> dict[str, Any]:
    m = mot.lower()
    if m not in INDICES:
        return {"mot": m, "statut": "UNIQUE_OU_INCONNU", "sens": m}
    jetons = set(re.findall(r"[a-zàâçéèêëîïôùûüÿœæ]+", contexte.lower()))
    gagnants = [s for s, idx in INDICES[m].items() if jetons & idx]
    if len(gagnants) == 1:
        return {"mot": m, "statut": "DESAMBIGUISE", "sens": gagnants[0]}
    return {"mot": m, "statut": "AMBIGU", "sens": None, "candidats": gagnants}
