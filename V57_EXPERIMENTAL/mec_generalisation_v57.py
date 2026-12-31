"""
M10 — mec_generalisation_v57.py
Distinction interpolation / extrapolation / transfert incompatible.
"""
from __future__ import annotations


def classifier_generalisation(x: float, x_min: float, x_max: float, meme_domaine: bool = True) -> str:
    if not meme_domaine:
        return "TRANSFERT_HYPOTHETIQUE"
    if x_min <= x <= x_max:
        return "INTERPOLATION"
    return "EXTRAPOLATION"
