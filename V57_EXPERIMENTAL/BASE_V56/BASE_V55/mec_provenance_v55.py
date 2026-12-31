"""
M04 — mec_provenance_v55.py
Provenance unique et traçabilité vérifiable pour chaque connaissance.
"""
from __future__ import annotations

import hashlib


def creer_connaissance(doc_id: str, paragraphe: int, phrase: int, passage: str, classe: str, cle: str = "", valeur=None, date_ctx: str = "") -> dict:
    raw = f"{doc_id}:{paragraphe}:{phrase}:{passage}"
    kid = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:12]
    valide = bool(doc_id and passage and passage.strip()) and classe == "FAIT_EXPLICITE"
    return {
        "id": kid,
        "doc_id": doc_id,
        "paragraphe": paragraphe,
        "phrase": phrase,
        "passage": passage,
        "classe_epistemique": classe,
        "cle": cle,
        "valeur": valeur,
        "date_contexte": date_ctx,
        "methode": "EXTRACTION_DETERMINISTE_V55",
        "statut_validation": "FAIT_VALIDE" if valide else "NON_PROMU",
    }
