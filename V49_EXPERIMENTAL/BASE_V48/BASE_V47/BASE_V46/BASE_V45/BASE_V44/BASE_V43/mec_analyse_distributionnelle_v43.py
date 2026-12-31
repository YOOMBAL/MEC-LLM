"""
mec_analyse_distributionnelle_v43.py — MEC-LLM V43 : Analyse distributionnelle
===============================================================================
Compare deux termes par recouvrement de leurs contextes d'emploi (similarité Jaccard)
sans fusion automatique.
"""
from __future__ import annotations

from typing import Any


def similarite_contextes(ctx_a: set[str], ctx_b: set[str]) -> dict[str, Any]:
    union = ctx_a | ctx_b
    if not union:
        return {"score": 0.0, "statut": "INCONNU", "fusion_auto": False}
    inter = ctx_a & ctx_b
    score = round(len(inter) / len(union), 4)
    statut = "PROXIMITÉ_SEMANTIQUE" if score >= 0.5 else "CONCEPTS_DISTINCTS"
    return {"score": score, "statut": statut, "fusion_auto": False}
