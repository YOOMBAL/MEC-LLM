"""
mec_semantique_compositionnelle_v40.py — MEC-LLM V40 : Sémantique compositionnelle
===================================================================================
Transforme l'analyse grammaticale en représentation sémantique structurée :
  agent -> action -> patient (+ destinataire, négation, modalité, cause).
"""
from __future__ import annotations

from typing import Any

from mec_grammaire_compositionnelle_v40 import analyser_phrase


def construire_sens(phrase: str) -> dict[str, Any]:
    g = analyser_phrase(phrase)
    if g["statut"] != "ANALYSE":
        return {"statut": "INCERTAIN", "phrase": phrase, "raison": "structure_non_reconnue"}
    return {
        "statut": "COMPOSE",
        "phrase": phrase,
        "agent": g["sujet"],
        "action": g["verbe"],
        "patient": g["objet"],
        "destinataire": g["destinataire"],
        "negation": g["negation"],
        "modalite": g["modalite"],
        "cause": g["cause"],
        "polarite": "NEGATIVE" if g["negation"] else "AFFIRMATIVE",
    }


def memes_roles(sens_a: dict[str, Any], sens_b: dict[str, Any]) -> bool:
    return (
        sens_a.get("agent") == sens_b.get("agent")
        and sens_a.get("action") == sens_b.get("action")
        and sens_a.get("patient") == sens_b.get("patient")
        and sens_a.get("negation") == sens_b.get("negation")
        and sens_a.get("modalite") == sens_b.get("modalite")
    )
