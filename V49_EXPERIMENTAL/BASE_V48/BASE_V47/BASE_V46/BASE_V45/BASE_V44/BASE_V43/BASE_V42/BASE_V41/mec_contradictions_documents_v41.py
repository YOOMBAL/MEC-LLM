"""
mec_contradictions_documents_v41.py — MEC-LLM V41 : Contradictions inter-documents
===================================================================================
Détecte les affirmations incompatibles entre documents (ex: même sujet, valeurs distinctes).
"""
from __future__ import annotations

from typing import Any


def detecter_contradictions(affirmations: list[dict[str, Any]]) -> list[dict[str, Any]]:
    par_cle: dict[str, dict[str, Any]] = {}
    contradictions: list[dict[str, Any]] = []
    for a in affirmations:
        cle = a["cle"]
        if cle in par_cle and par_cle[cle]["valeur"] != a["valeur"]:
            contradictions.append({
                "cle": cle,
                "doc_a": par_cle[cle]["source"], "valeur_a": par_cle[cle]["valeur"],
                "doc_b": a["source"], "valeur_b": a["valeur"],
            })
        else:
            par_cle[cle] = a
    return contradictions
