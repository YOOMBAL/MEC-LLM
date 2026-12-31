"""
mec_concepts_v51.py — MEC-LLM V51 : M01 Identification, M02 Concepts, M03 Relations
====================================================================================
"""
from __future__ import annotations

from typing import Any


class ModeleConceptuelV51:
    def __init__(self) -> None:
        self.concepts: dict[str, dict[str, Any]] = {}
        self.relations: list[dict[str, Any]] = []

    def definir(self, cid: str, nom: str, proprietes: dict[str, Any], statut: str = "HYPOTHESE") -> None:
        self.concepts[cid] = {"id": cid, "nom": nom, "proprietes": dict(proprietes), "statut": statut}

    def relier(self, src: str, rel: str, dst: str, provenance: str, transitive: bool = False) -> None:
        self.relations.append({"src": src, "rel": rel, "dst": dst, "provenance": provenance, "transitive": transitive})
