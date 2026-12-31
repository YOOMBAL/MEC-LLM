"""
M02 — mec_analyse_documentaire_v56.py
Analyse de documents : définitions, exemples, conclusions et faits explicites.
"""
from __future__ import annotations

import re


def analyser_document(doc: dict) -> dict:
    texte = doc.get("texte", "")
    phrases = [p.strip() for p in re.split(r"(?<=[.!?])\s+", texte) if p.strip()]
    definitions = [p for p in phrases if any(k in p.lower() for k in ("est défini comme", "est defini comme", "désigne", "signifie"))]
    exemples = [p for p in phrases if any(k in p.lower() for k in ("par exemple", "exemple :", "notamment"))]
    conclusions = [p for p in phrases if any(k in p.lower() for k in ("donc", "en conclusion", "par conséquent"))]
    return {
        "doc_id": doc.get("doc_id", ""),
        "nb_phrases": len(phrases),
        "definitions": definitions,
        "exemples": exemples,
        "conclusions": conclusions,
    }
