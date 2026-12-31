"""
mec_memoire_documentaire_v41.py — MEC-LLM V41 : Mémoire documentaire
=====================================================================
Conserve les informations extraites de plusieurs documents avec leur provenance exacte.
"""
from __future__ import annotations

from typing import Any

from mec_representation_document_v41 import DocumentV41


class MemoireDocumentaireV41:
    def __init__(self) -> None:
        self.documents: dict[str, DocumentV41] = {}
        self.index: list[dict[str, Any]] = []

    def ajouter_document(self, doc: DocumentV41) -> None:
        self.documents[doc.doc_id] = doc
        for ph in doc.phrases:
            self.index.append({
                "doc_id": doc.doc_id,
                "localisation": ph.localisation,
                "texte": ph.texte,
                "statut": "EXPLICITE",
            })

    def rechercher(self, terme: str) -> list[dict[str, Any]]:
        t = terme.lower()
        return [e for e in self.index if t in e["texte"].lower()]
