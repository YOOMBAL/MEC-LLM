"""
M10 — mec_generalisation_structurelle_v58.py
Classification des transferts structurels (interpolation, extrapolation, invalide).
"""
from __future__ import annotations


def qualifier_transfert(x: float, x_min: float, x_max: float, meme_domaine: bool) -> str:
    if not meme_domaine:
        return "TRANSFERT_HYPOTHETIQUE"
    if x_min <= x <= x_max:
        return "INTERPOLATION"
    return "EXTRAPOLATION"
