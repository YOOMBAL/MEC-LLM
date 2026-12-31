"""
M06 — mec_simulation_v57.py
Simulation isolée à partir d'un modèle linéaire (ne modifie jamais la mémoire validée).
"""
from __future__ import annotations


def simuler_modele(modele: dict, x: float) -> dict:
    p = modele["parametres"]
    y = p["pente"] * x + p["ordonnee"]
    return {
        "modele_id": modele["id"],
        "x": x,
        "y_simule": round(y, 4),
        "type": "SIMULATION_ISOLEE",
    }
