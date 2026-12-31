"""
M02 — mec_modeles_v57.py
Construction de modèles explicatifs concurrents (statut HYPOTHESE_MODELE).
"""
from __future__ import annotations


def construire_modele(modele_id: str, domaine: str, variables: list[str], pente: float, ordonnee: float = 0.0, source: str = "") -> dict:
    return {
        "id": modele_id,
        "domaine": domaine,
        "variables": list(variables),
        "parametres": {"pente": pente, "ordonnee": ordonnee},
        "source": source,
        "statut": "HYPOTHESE_MODELE",
    }
