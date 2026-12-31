"""
mec_contradictions_v36.py — MEC-LLM V36 : Détection des contradictions
=======================================================================
Détecte les oppositions directes entre faits enregistrés sans les résoudre
silencieusement.
"""
from __future__ import annotations

from typing import Any

from mec_memoire_cumulative_v36 import MemoireCumulativeV36


def detecter_contradictions(memoire: MemoireCumulativeV36) -> list[dict[str, Any]]:
    par_sp: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for k in memoire.connaissances.values():
        if k["archivee"] or k["obsolete"]:
            continue
        par_sp.setdefault((k["sujet"], k["relation"]), []).append(k)

    contradictions: list[dict[str, Any]] = []
    for (sujet, rel), items in sorted(par_sp.items()):
        valeurs = {i["objet"] for i in items}
        if len(valeurs) > 1:
            contradictions.append({
                "sujet": sujet,
                "relation": rel,
                "valeurs": sorted(map(str, valeurs)),
                "ids": [i["id"] for i in items],
            })
    return contradictions
