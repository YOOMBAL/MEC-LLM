"""
M08 — mec_generalisation_v54.py
Généralisation structurelle : évaluation d'une combinaison inédite de bornes
et de portée (sans règle spéciale codée pour chaque exemple).
"""
from __future__ import annotations

from mec_composition_v54 import composer_enonce
from mec_quantificateurs_v54 import agreger_quantites


def evaluer_structure_inedite(texte: str, valeur_unitaire: int | float, nb_entites: int = 1) -> dict:
    comp = composer_enonce(texte)
    contraintes = comp["contraintes"]
    if not contraintes:
        return {"statut": "ABSTENTION", "respecte": None, "composition": comp}

    respecte = True
    details = []
    for c in contraintes:
        portee = c["portee"]
        val_eval = valeur_unitaire
        if portee == "TOTAL":
            val_eval = agreger_quantites(valeur_unitaire, nb_entites, "INDIVIDUEL")["total"]
        op, cv = c["operateur"], c["valeur"]
        ok = (
            val_eval <= cv if op == "<=" else
            val_eval < cv if op == "<" else
            val_eval >= cv if op == ">=" else
            val_eval > cv if op == ">" else
            val_eval == cv
        )
        if not ok:
            respecte = False
        details.append({"contrainte": c, "val_evaluee": val_eval, "ok": ok})

    return {"statut": "RESOLU", "respecte": respecte, "details": details, "composition": comp}
