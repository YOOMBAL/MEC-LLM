"""
M09 — mec_revision_modeles_v57.py
Révision d'un modèle à partir des erreurs observées en conservant l'historique.
"""
from __future__ import annotations

from mec_modeles_v57 import construire_modele


def reviser_modele(ancien: dict, xs: list[float], ys: list[float], nouveau_id: str) -> dict:
    if len(xs) < 2 or xs[-1] == xs[0]:
        return {"statut": "REVISON_IMPOSSIBLE", "modele": ancien, "historique": [ancien]}
    pente = (ys[-1] - ys[0]) / (xs[-1] - xs[0])
    ordonnee = ys[0] - pente * xs[0]
    nouveau = construire_modele(nouveau_id, ancien["domaine"], ancien["variables"], round(pente, 4), round(ordonnee, 4), source="REVISION_OBS")
    nouveau["statut"] = "MODELE_REVISE"
    return {
        "statut": "REVISE",
        "ancien": ancien,
        "nouveau": nouveau,
        "historique": [ancien, nouveau],
    }
