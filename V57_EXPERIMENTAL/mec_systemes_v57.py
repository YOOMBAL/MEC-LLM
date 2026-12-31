"""
M01 — mec_systemes_v57.py
Identification et représentation d'un système distinct de son environnement.
"""
from __future__ import annotations


def definir_systeme(nom: str, elements: list[str], entrees: list[str], sorties: list[str], environnement: list[str]) -> dict:
    return {
        "nom": nom,
        "elements": list(elements),
        "entrees": list(entrees),
        "sorties": list(sorties),
        "environnement": list(environnement),
        "frontiere_definie": bool(elements and environnement),
    }
