"""
mec_apprentissage_modeles_v45.py — MEC-LLM V45 : Apprentissage à partir de corpus
==================================================================================
"""
from __future__ import annotations

from typing import Any

from mec_decouverte_structures_v45 import decouvrir_structure


def apprendre_depuis_corpus(documents: list[dict[str, Any]]) -> dict[str, Any]:
    st = decouvrir_structure(documents)
    return {
        "nb_documents": len(documents),
        "provenances": [d.get("source", "inconnue") for d in documents],
        "structure": st,
    }
