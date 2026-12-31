"""
M02 — mec_extraction_connaissances_v55.py
Extraction d'entités, dates, quantités et unités avec passage source exact.
"""
from __future__ import annotations

import re


def extraire_depuis_phrase(phrase: dict) -> dict:
    texte = phrase["texte"]
    entites = sorted(set(
        m.group(1) for m in re.finditer(r"\b([A-ZÀ-ÖØ-Þ][a-zà-öø-ÿ]+)\b", texte)
        if m.group(1).lower() not in {"le", "la", "les", "un", "une", "des", "en", "si", "il", "elle", "on", "ce", "cette", "selon", "mais", "car", "donc", "puis"}
    ))
    dates = re.findall(r"\b(?:19|20)\d{2}\b", texte)
    quantites = [
        {"valeur": float(v.replace(",", ".")) if ("," in v or "." in v) else int(v), "unite": u.lower()}
        for v, u in re.findall(r"\b(\d+(?:[.,]\d+)?)\s*(euros?|€|kg|g|km|m|l|litres?|heures?|h|jours?|%)\b", texte, re.IGNORECASE)
    ]
    return {
        "doc_id": phrase["doc_id"],
        "paragraphe": phrase["paragraphe"],
        "phrase": phrase["phrase"],
        "passage": texte,
        "entites": entites,
        "dates": dates,
        "quantites": quantites,
    }
