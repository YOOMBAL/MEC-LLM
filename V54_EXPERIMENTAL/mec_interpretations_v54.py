"""
M09 — mec_interpretations_v54.py
Détection des interprétations concurrentes lorsqu'un énoncé est ambigu.
"""
from __future__ import annotations

from mec_composition_v54 import composer_enonce


def detecter_interpretations(texte: str) -> dict:
    comp = composer_enonce(texte)
    interpretations: list[str] = []
    if comp["portees_emboitees"]["ambigue"]:
        interpretations.extend(["PORTEE_LARGE", "PORTEE_ETROITE"])
    if len(comp["contraintes"]) == 1 and comp["contraintes"][0]["portee"] == "NON_SPECIFIEE":
        interpretations.extend(["PORTEE_TOTALE", "PORTEE_UNITAIRE"])
    if not interpretations:
        interpretations.append("INTERPRETATION_UNIQUE")
    return {
        "ambigue": len(interpretations) > 1,
        "interpretations": interpretations,
        "nb_interpretations": len(interpretations),
    }
