"""
mec_similarite_groupes_v49.py — MEC-LLM V49 : M03 Similarité & M04 Regroupement
================================================================================
Regroupe des éléments sans étiquettes selon un seuil de similarité explicite.
"""
from __future__ import annotations

from typing import Any


def similarite_jaccard(a: set[str], b: set[str]) -> float:
    u = a | b
    return round(len(a & b) / len(u), 4) if u else 0.0


def regrouper_sans_etiquettes(elements: list[dict[str, Any]], seuil: float = 0.5) -> list[list[str]]:
    groupes: list[tuple[set[str], list[str]]] = []
    for el in elements:
        feats = set(el.get("feats", []))
        place = False
        for proto, membres in groupes:
            if similarite_jaccard(proto, feats) >= seuil:
                membres.append(el["id"])
                place = True
                break
        if not place:
            groupes.append((feats, [el["id"]]))
    return [m for _, m in groupes]
