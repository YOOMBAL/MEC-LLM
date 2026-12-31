"""
M11 — mec_resolution_v53.py
Vérification et résolution de contraintes sémantiques extraites du texte brut.
"""
from __future__ import annotations

from mec_normalisation_v53 import normaliser_enonce


def verifier_valeur_contre_texte(valeur: int | float, unite: str, texte: str) -> dict:
    rep = normaliser_enonce(texte)
    contraintes = rep["contraintes"]
    if not contraintes:
        return {"statut": "SOUS_DETERMINE", "respecte": None, "representation": rep}

    respecte = True
    details = []
    for c in contraintes:
        op, cv = c["operateur"], c["valeur"]
        ok = True
        if op == "<=":
            ok = valeur <= cv
        elif op == ">=":
            ok = valeur >= cv
        elif op == "<":
            ok = valeur < cv
        elif op == ">":
            ok = valeur > cv
        elif op == "==":
            ok = valeur == cv
        if not ok:
            respecte = False
        details.append({"contrainte": c, "ok": ok})

    return {
        "statut": "RESOLU",
        "respecte": respecte,
        "valeur": valeur,
        "unite": unite,
        "details": details,
        "representation": rep,
    }
