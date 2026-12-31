"""
mec_comprehension_discours_v41.py — MEC-LLM V41 : Relations de discours
======================================================================
Identifie les relations explicites entre phrases (conséquence, cause, opposition,
addition, chronologie) sans inventer de causalité implicite.
"""
from __future__ import annotations

import re
from typing import Any

from mec_representation_document_v41 import DocumentV41

MARQUEURS = [
    ("CONSEQUENCE", r"\b(donc|par conséquent|ainsi|alors)\b"),
    ("OPPOSITION", r"\b(mais|cependant|toutefois|pourtant)\b"),
    ("CAUSE", r"\b(car|parce qu'|parce que|puisque)\b"),
    ("CHRONOLOGIE", r"\b(ensuite|puis|après|enfin)\b"),
    ("ADDITION", r"\b(de plus|en outre|également)\b"),
    ("CONDITION", r"\b(si\b|à condition)\b"),
]


def analyser_discours(doc: DocumentV41) -> list[dict[str, Any]]:
    rels: list[dict[str, Any]] = []
    for i in range(1, len(doc.phrases)):
        t = doc.phrases[i].texte.lower()
        for rel, pat in MARQUEURS:
            if re.search(pat, t):
                rels.append({
                    "relation": rel,
                    "source": doc.phrases[i - 1].localisation,
                    "cible": doc.phrases[i].localisation,
                    "explicite": True,
                })
                break
    doc.relations_discours = rels
    return rels
