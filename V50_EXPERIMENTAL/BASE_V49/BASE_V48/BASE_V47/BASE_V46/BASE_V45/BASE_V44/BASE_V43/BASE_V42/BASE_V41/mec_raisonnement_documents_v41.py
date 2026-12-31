"""
mec_raisonnement_documents_v41.py — MEC-LLM V41 : Raisonnement multi-passages
==============================================================================
Répond à une question à partir des preuves localisées dans la mémoire documentaire.
"""
from __future__ import annotations

from typing import Any

from mec_memoire_documentaire_v41 import MemoireDocumentaireV41


def repondre_multi_passages(mem: MemoireDocumentaireV41, termes_cles: list[str]) -> dict[str, Any]:
    preuves: list[dict[str, Any]] = []
    vues: set[str] = set()
    for t in termes_cles:
        for e in mem.rechercher(t):
            if e["localisation"] not in vues:
                vues.add(e["localisation"])
                preuves.append(e)
    if not preuves:
        return {"statut": "INCONNU", "preuves": [], "nb_passages": 0}
    return {"statut": "TROUVE", "preuves": preuves, "nb_passages": len(preuves)}
