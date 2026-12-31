"""
M07 — mec_raisonnement_v54.py
Raisonnement multi-étapes avec trace complète des prémisses, règles et conclusions.
"""
from __future__ import annotations


def enchainer_regles(premisses: set[str], regles: list[tuple[set[str], str, str]]) -> dict:
    faits = set(premisses)
    trace: list[dict] = []
    change = True
    while change:
        change = False
        for conds, conclusion, nom_regle in regles:
            if conds.issubset(faits) and conclusion not in faits:
                faits.add(conclusion)
                trace.append({
                    "regle": nom_regle,
                    "premisses": sorted(conds),
                    "conclusion": conclusion,
                })
                change = True
    return {"faits_finaux": sorted(faits), "trace": trace, "nb_etapes": len(trace)}
