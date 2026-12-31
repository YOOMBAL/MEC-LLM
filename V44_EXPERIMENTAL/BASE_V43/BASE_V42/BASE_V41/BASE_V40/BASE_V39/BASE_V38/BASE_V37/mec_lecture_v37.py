"""
mec_lecture_v37.py — MEC-LLM V37 : Compréhension de textes
===========================================================
Lit un texte, sépare les phrases, extrait les concepts et distingue
faits vs opinions.
"""
from __future__ import annotations

import re
from typing import Any

from mec_semantique_v37 import extraire_unites_sens


def lire_texte(texte: str) -> dict[str, Any]:
    phrases = [p.strip() for p in re.split(r"(?<=[.!?])\s+", texte.strip()) if p.strip()]
    items = []
    concepts_totaux: list[str] = []
    for p in phrases:
        u = extraire_unites_sens(p)
        est_opinion = bool(re.search(r"\b(je pense|selon moi|semble|préférable|meilleur)\b", p.lower()))
        items.append({
            "phrase": p,
            "nature": "OPINION" if est_opinion else "FAIT",
            "concepts": u["concepts"],
            "negation": u["negation"],
        })
        for c in u["concepts"]:
            if c not in concepts_totaux:
                concepts_totaux.append(c)
    return {"nb_phrases": len(phrases), "concepts": concepts_totaux, "phrases": items}
