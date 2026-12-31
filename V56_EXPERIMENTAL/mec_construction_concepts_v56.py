"""
M03 — mec_construction_concepts_v56.py
Construction structurée de concepts sans fusion lexicale abusive.
"""
from __future__ import annotations

import hashlib


def construire_concept(nom: str, definition: str, domaine: str, source_id: str, proprietes: list[str] | None = None) -> dict:
    cid = hashlib.sha256(f"{domaine}:{nom.lower().strip()}".encode("utf-8")).hexdigest()[:12]
    valide = bool(nom.strip() and definition.strip() and source_id.strip())
    return {
        "id": cid,
        "nom": nom.strip(),
        "definition": definition.strip(),
        "domaine": domaine,
        "proprietes": list(proprietes or []),
        "sources": [source_id] if source_id else [],
        "statut": "CONCEPT_VALIDE" if valide else "CONCEPT_INCOMPLET",
    }
