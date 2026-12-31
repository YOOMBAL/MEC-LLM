"""
M04 — mec_conception_experiences_v58.py
Conception d'une expérience discriminante entre deux fonctions candidates.
"""
from __future__ import annotations


def choisir_point_discriminant(fn_a, fn_b, candidats_x: list[float]) -> dict:
    meilleur_x = None
    max_ecart = -1.0
    for x in candidats_x:
        ecart = abs(fn_a(x) - fn_b(x))
        if ecart > max_ecart:
            max_ecart = ecart
            meilleur_x = x
    return {
        "x_choisi": meilleur_x,
        "ecart_predit": round(max_ecart, 4),
        "discriminante": max_ecart > 0,
    }
