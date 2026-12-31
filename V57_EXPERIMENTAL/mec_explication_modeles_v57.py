"""
M11 — mec_explication_modeles_v57.py
Explication structurée et traçable d'un modèle et de ses prédictions.
"""
from __future__ import annotations


def expliquer_modele(modele: dict, confrontation: dict | None = None) -> str:
    p = modele["parametres"]
    base = f"Modèle {modele['id']} ({modele['domaine']}) : y = {p['pente']}*x + {p['ordonnee']} [statut={modele['statut']}]."
    if confrontation:
        base += f" Confrontation : prédit={confrontation['y_predit']}, observé={confrontation['y_observe']}, verdict={confrontation['verdict']}."
    return base
