"""
M11 — mec_resolution_v54.py
Orchestrateur de résolution intégrée V54 à partir du texte français brut.
"""
from __future__ import annotations

from mec_generalisation_v54 import evaluer_structure_inedite
from mec_interpretations_v54 import detecter_interpretations


def resoudre_v54(texte: str, valeur_unitaire: int | float, nb_entites: int = 1) -> dict:
    interps = detecter_interpretations(texte)
    eval_res = evaluer_structure_inedite(texte, valeur_unitaire, nb_entites)
    return {
        "statut": eval_res["statut"],
        "respecte": eval_res["respecte"],
        "interpretations": interps,
        "details": eval_res.get("details", []),
        "composition": eval_res["composition"],
    }
