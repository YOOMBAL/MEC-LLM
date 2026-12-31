"""
M01 — mec_observation_reguliere_v58.py
Identification de régularités candidates à partir de séries (x, y).
"""
from __future__ import annotations


def identifier_regularite(points: list[tuple[float, float]]) -> dict:
    if len(points) < 2:
        return {"type": "INCONNU", "statut": "INSUFFISANT", "nb_points": len(points)}
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    pentes = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(len(points) - 1) if xs[i + 1] != xs[i]]
    if pentes and all(abs(p - pentes[0]) < 1e-6 for p in pentes):
        return {
            "type": "LINEAIRE",
            "pente": round(pentes[0], 4),
            "ordonnee": round(ys[0] - pentes[0] * xs[0], 4),
            "statut": "DECOUVERTE_CANDIDATE",
        }
    return {"type": "NON_LINEAIRE_OU_BRUITE", "statut": "DECOUVERTE_CANDIDATE", "nb_points": len(points)}
