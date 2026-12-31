"""
M03 — mec_decouverte_regles_v58.py
Découverte de règles candidates (linéaire, quadratique, constante).
"""
from __future__ import annotations


def decouvrir_regle(points: list[tuple[float, float]]) -> dict:
    if len(points) < 3:
        return {"type": "INCONNUE", "statut": "DONNEES_INSUFFISANTES"}
    if all(abs(y - x * x) < 1e-6 for x, y in points):
        return {"type": "QUADRATIQUE", "formule": "y = x^2", "statut": "CANDIDATE"}
    if all(abs(y - points[0][1]) < 1e-6 for _, y in points):
        return {"type": "CONSTANTE", "formule": f"y = {points[0][1]}", "statut": "CANDIDATE"}
    x0, y0 = points[0]
    x1, y1 = points[1]
    if x1 != x0:
        a = (y1 - y0) / (x1 - x0)
        b = y0 - a * x0
        if all(abs(y - (a * x + b)) < 1e-6 for x, y in points):
            return {"type": "LINEAIRE", "a": round(a, 4), "b": round(b, 4), "formule": f"y = {a}*x + {b}", "statut": "CANDIDATE"}
    return {"type": "COMPLEXE_OU_INCONNUE", "statut": "A_APPROFONDIR"}
