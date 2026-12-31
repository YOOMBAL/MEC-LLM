"""
M03 — mec_negations_v53.py
Analyse de la négation et de sa portée (simple, interdiction, partielle, double négation).
"""
from __future__ import annotations


def analyser_negations(texte: str) -> dict:
    tl = (texte or "").lower()
    types: list[str] = []
    if "interdit de" in tl or "interdiction" in tl:
        types.append("INTERDICTION")
    if "pas obligatoire" in tl or "n'est pas obligatoire" in tl:
        types.append("ABSENCE_OBLIGATION")
    if "ne doit pas être inférieur" in tl or "ne doit pas etre inferieur" in tl:
        types.append("NEGATION_BORNE_INFERIEURE")
    if "ne dépasse pas" in tl or "ne depasse pas" in tl or "ne peut pas dépasser" in tl or "ne peut excéder" in tl:
        types.append("NEGATION_DEPASSEMENT")
    if "tous " in tl and "ne sont pas" in tl:
        types.append("NEGATION_PARTIELLE")
    if "aucun" in tl and "ne doit" in tl:
        types.append("NEGATION_UNIVERSELLE")
    if tl.count(" ne ") + tl.count(" pas ") >= 4:
        types.append("DOUBLE_NEGATION_POSSIBLE")

    return {
        "presente": bool(types) or (" pas " in tl or "ne " in tl or "sans " in tl),
        "types": types,
    }
