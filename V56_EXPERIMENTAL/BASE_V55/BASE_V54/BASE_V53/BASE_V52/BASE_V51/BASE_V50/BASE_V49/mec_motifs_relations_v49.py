"""
mec_motifs_relations_v49.py — MEC-LLM V49 : M05 Motifs & M06 Relations
=======================================================================
Distingue une régularité additive d'une série sans règle exploitable, et
ne déduit jamais de causalité à partir d'une simple cooccurrence.
"""
from __future__ import annotations

from typing import Any

from mec_donnees_brutes_v49 import extraire_caracteristiques_serie


def detecter_regle_additive(seq: list[float]) -> dict[str, Any]:
    car = extraire_caracteristiques_serie(seq)
    if car["constante_additive"]:
        return {"statut": "REGULARITE_CANDIDATE", "pas": car["ecarts"][0]}
    return {"statut": "AUCUNE_REGULARITE_DETECTEE", "pas": None}


def proposer_relation_cooccurrence(a: str, b: str, count: int) -> dict[str, Any]:
    return {
        "a": a, "b": b, "cooccurrences": count,
        "type": "CORRELATION",
        "causalite_demontree": False,
    }
