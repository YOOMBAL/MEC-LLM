"""
M03 — mec_variables_v57.py
Identification des variables et contrôle dimensionnel.
"""
from __future__ import annotations


def declarer_variable(nom: str, role: str, unite: str) -> dict:
    return {"nom": nom, "role": role, "unite": unite}


def verifier_coherence_unites(u_gauche: str, u_droite: str) -> bool:
    return bool(u_gauche) and u_gauche == u_droite
