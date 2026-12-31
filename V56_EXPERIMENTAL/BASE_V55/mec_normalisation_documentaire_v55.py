"""
M05 — mec_normalisation_documentaire_v55.py
Normalisation d'unités et de termes sans fusion abusive.
"""
from __future__ import annotations

_UNITES = {"euros": "EUR", "euro": "EUR", "€": "EUR", "kg": "kg", "g": "g", "km": "km", "m": "m", "l": "L", "litres": "L", "litre": "L", "heures": "h", "heure": "h", "jours": "j", "jour": "j"}


def normaliser_unite(u: str) -> str:
    return _UNITES.get((u or "").lower().strip(), (u or "").lower().strip())


def normaliser_cle(cle: str) -> str:
    return (cle or "").lower().strip()
