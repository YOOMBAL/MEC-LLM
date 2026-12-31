"""
mec_representation_document_v41.py — MEC-LLM V41 : Représentation de documents
===============================================================================
Structure un document en paragraphes et phrases avec provenance exacte (doc_id, para, phrase).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class PhraseDoc:
    doc_id: str
    para_idx: int
    phrase_idx: int
    texte: str
    analyse: dict[str, Any] = field(default_factory=dict)

    @property
    def localisation(self) -> str:
        return f"{self.doc_id}:P{self.para_idx}:S{self.phrase_idx}"


@dataclass
class DocumentV41:
    doc_id: str
    titre: str = ""
    origine: str = "inconnu"
    date: str = ""
    phrases: list[PhraseDoc] = field(default_factory=list)
    relations_discours: list[dict[str, Any]] = field(default_factory=list)

    def localiser(self, mot_cle: str) -> list[str]:
        m = mot_cle.lower()
        return [p.localisation for p in self.phrases if m in p.texte.lower()]
