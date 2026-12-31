"""
M01 — mec_lecture_documentaire_v55.py
Lecture de textes français, segmentation en paragraphes/phrases avec positions exactes.
"""
from __future__ import annotations

import re


def lire_document(doc_id: str, texte: str) -> dict:
    brut = texte or ""
    if not brut.strip():
        return {"doc_id": doc_id, "statut": "INCOMPLET_VIDE", "paragraphes": [], "phrases": []}

    paragraphes = []
    phrases = []
    idx_p = 0
    for m_p in re.finditer(r"[^\n]+", brut):
        ptxt = m_p.group(0).strip()
        if not ptxt:
            continue
        paragraphes.append({"index": idx_p, "debut": m_p.start(), "fin": m_p.end(), "texte": ptxt})
        idx_s = 0
        for m_s in re.finditer(r"[^.!?]+[.!?]?", ptxt):
            stxt = m_s.group(0).strip()
            if stxt:
                phrases.append({
                    "doc_id": doc_id,
                    "paragraphe": idx_p,
                    "phrase": idx_s,
                    "debut": m_p.start() + m_s.start(),
                    "fin": m_p.start() + m_s.end(),
                    "texte": stxt,
                })
                idx_s += 1
        idx_p += 1

    return {
        "doc_id": doc_id,
        "statut": "LISIBLE",
        "nb_paragraphes": len(paragraphes),
        "nb_phrases": len(phrases),
        "paragraphes": paragraphes,
        "phrases": phrases,
    }
