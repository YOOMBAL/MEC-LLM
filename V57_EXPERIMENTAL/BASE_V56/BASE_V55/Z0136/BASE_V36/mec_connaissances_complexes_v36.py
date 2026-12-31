"""
mec_connaissances_complexes_v36.py — MEC-LLM V36 : Composition de connaissances
================================================================================
Combine deux connaissances élémentaires chaînées (A->B et B->C) en produisant
une connaissance dérivée HYPOTHESE traçant ses dépendances exactes.
"""
from __future__ import annotations

from typing import Any

from mec_memoire_cumulative_v36 import MemoireCumulativeV36


def composer_relations(memoire: MemoireCumulativeV36, rel1: str, rel2: str, rel_out: str) -> list[dict[str, Any]]:
    k1s = [k for k in memoire.connaissances.values() if k["relation"] == rel1 and not k["obsolete"] and not k["archivee"]]
    k2s = [k for k in memoire.connaissances.values() if k["relation"] == rel2 and not k["obsolete"] and not k["archivee"]]
    produites: list[dict[str, Any]] = []
    for a in k1s:
        for b in k2s:
            if a["objet"] == b["sujet"]:
                k = memoire.ajouter(
                    sujet=a["sujet"],
                    relation=rel_out,
                    objet=b["objet"],
                    statut="HYPOTHESE",
                    provenance=f"composition({a['id']},{b['id']})",
                    dependances=[a["id"], b["id"]],
                )
                produites.append(k)
    return produites
