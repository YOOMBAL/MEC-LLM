"""
M05 — mec_normalisation_v53.py
Normalisation sémantique indépendante de la formulation de surface.
Conserve la provenance, la portée, l'opérateur (strict vs inclusif) et l'unité.
"""
from __future__ import annotations

from mec_composition_semantique_v53 import composer_contraintes
from mec_conditions_v53 import analyser_conditions
from mec_negations_v53 import analyser_negations


def normaliser_enonce(texte: str, variable: str = "valeur", source_id: str = "enonce") -> dict:
    contraintes = composer_contraintes(texte)
    negations = analyser_negations(texte)
    conditions = analyser_conditions(texte)

    norm_contraintes = [
        {
            "variable": variable,
            "operateur": c["operateur"],
            "valeur": c["valeur"],
            "unite": c["unite"],
            "portee": c["portee"],
            "inclusive": c["inclusive"],
            "extrait": c["extrait"],
            "source_id": source_id,
        }
        for c in contraintes
    ]
    return {
        "variable": variable,
        "contraintes": norm_contraintes,
        "negations": negations,
        "conditions": conditions,
        "provenance": {"source_id": source_id, "texte_original": texte},
    }


def sont_equivalentes(rep_a: dict, rep_b: dict) -> bool:
    def _sig(rep: dict) -> list[tuple]:
        return sorted(
            (c["operateur"], c["valeur"], c["unite"], c["portee"])
            for c in rep.get("contraintes", [])
        )
    sa, sb = _sig(rep_a), _sig(rep_b)
    return bool(sa) and sa == sb
