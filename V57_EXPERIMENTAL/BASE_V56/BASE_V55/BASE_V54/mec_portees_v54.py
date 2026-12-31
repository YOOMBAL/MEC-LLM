"""
M02 — mec_portees_v54.py
Détection des portées emboîtées (négation sur condition, condition sur négation,
exception sur interdiction, ambiguïté de portée).
"""
from __future__ import annotations


def analyser_portees_emboitees(texte: str) -> dict:
    tl = (texte or "").lower()
    niveaux: list[str] = []

    if ("ne " in tl or "pas " in tl) and ("si " in tl):
        if tl.find("si ") < max(tl.find("ne "), tl.find("pas ")):
            niveaux.append("CONDITION_SUR_NEGATION")
        else:
            niveaux.append("NEGATION_SUR_CONDITION")

    if ("sauf" in tl or "excepté" in tl) and ("interdit" in tl or "ne doit pas" in tl):
        niveaux.append("EXCEPTION_SUR_INTERDICTION")

    if ("si " in tl) and any(k in tl for k in ("maximum", "minimum", "au plus", "au moins", "plafond", "seuil")):
        niveaux.append("QUANTITE_CONDITIONNEE")

    ambigue = len(niveaux) >= 2 and "sauf si" in tl
    return {
        "niveaux": niveaux,
        "profondeur": len(niveaux),
        "ambigue": ambigue,
    }
