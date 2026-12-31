"""
mec_concepts_v37.py — MEC-LLM V37 : Compréhension des concepts
===============================================================
Représente un concept avec identité stable, catégorie, propriétés, exemples,
exceptions, sources et statut explicite.
"""
from __future__ import annotations

from typing import Any


class RegistreConceptsV37:
    def __init__(self) -> None:
        self.concepts: dict[str, dict[str, Any]] = {}

    def definir(
        self,
        identite: str,
        categorie: str,
        definition: str,
        source: str,
        statut: str = "HYPOTHESE",
        exemples: list[str] | None = None,
        exceptions: list[str] | None = None,
        proprietes: dict[str, bool] | None = None,
    ) -> dict[str, Any]:
        cid = identite.strip().upper()
        c = {
            "identite": cid,
            "categorie": categorie,
            "definition": definition,
            "proprietes": dict(proprietes or {}),
            "exemples": list(exemples or []),
            "exceptions": list(exceptions or []),
            "sources": [source],
            "statut": statut,
        }
        self.concepts[cid] = c
        return c

    def obtenir(self, identite: str) -> dict[str, Any] | None:
        return self.concepts.get(identite.strip().upper())
