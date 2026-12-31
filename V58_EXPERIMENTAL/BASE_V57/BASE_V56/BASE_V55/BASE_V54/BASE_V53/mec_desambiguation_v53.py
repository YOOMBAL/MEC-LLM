"""
M08 — mec_desambiguation_v53.py
Désambiguïsation contextuelle prudente (conserve l'ambiguïté si non tranchée).
"""
from __future__ import annotations


def desambiguiser_terme(terme: str, contexte: str) -> dict:
    tl = (terme or "").lower()
    cl = (contexte or "").lower()
    if tl == "charge":
        if any(k in cl for k in ("électrique", "electrique", "volt", "batterie", "ampère")):
            return {"terme": terme, "sens": "CHARGE_ELECTRIQUE", "ambigu": False}
        if any(k in cl for k in ("euro", "fcfa", "budget", "financ", "coût", "dépense")):
            return {"terme": terme, "sens": "CHARGE_FINANCIERE", "ambigu": False}
        return {"terme": terme, "sens": "INDETERMINE", "ambigu": True}
    if tl == "limite":
        if any(k in cl for k in ("euro", "budget", "dépense")):
            return {"terme": terme, "sens": "LIMITE_BUDGETAIRE", "ambigu": False}
        if any(k in cl for k in ("mètre", "km", "distance", "espace", "zone")):
            return {"terme": terme, "sens": "LIMITE_SPATIALE", "ambigu": False}
        return {"terme": terme, "sens": "INDETERMINE", "ambigu": True}
    return {"terme": terme, "sens": "CONTEXTE_INSUFFISANT", "ambigu": True}
