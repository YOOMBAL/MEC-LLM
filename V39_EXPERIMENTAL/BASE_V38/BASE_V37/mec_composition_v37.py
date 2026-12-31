"""
mec_composition_v37.py — MEC-LLM V37 : Composition du sens
===========================================================
Représente un héritage simple avec blocage explicite par exception/négation.
"""
from __future__ import annotations

from typing import Any

from mec_concepts_v37 import RegistreConceptsV37


def evaluer_propriete_composee(
    registre: RegistreConceptsV37,
    concept_id: str,
    propriete: str,
) -> dict[str, Any]:
    c = registre.obtenir(concept_id)
    if c is None:
        return {"concept": concept_id, "propriete": propriete, "valeur": None, "statut": "INCONNU"}
    if propriete in c["proprietes"]:
        return {
            "concept": c["identite"],
            "propriete": propriete,
            "valeur": c["proprietes"][propriete],
            "statut": "DIRECT",
            "sources": c["sources"],
        }
    parent = registre.obtenir(c["categorie"])
    if parent is not None and propriete in parent["proprietes"]:
        if c["identite"].lower() in [e.lower() for e in parent["exceptions"]]:
            return {
                "concept": c["identite"],
                "propriete": propriete,
                "valeur": None,
                "statut": "BLOQUE_EXCEPTION",
                "sources": parent["sources"],
            }
        return {
            "concept": c["identite"],
            "propriete": propriete,
            "valeur": parent["proprietes"][propriete],
            "statut": "DEDUIT_CATEGORIE",
            "sources": parent["sources"],
        }
    return {"concept": c["identite"], "propriete": propriete, "valeur": None, "statut": "INCONNU"}
