"""
mec_memoire_v51.py — MEC-LLM V51 : M10 Mémoire & révision traçable
===================================================================
"""
from __future__ import annotations

from typing import Any


class MemoireModelesV51:
    def __init__(self) -> None:
        self.entrees: dict[str, dict[str, Any]] = {}
        self.historique: list[dict[str, Any]] = []

    def enregistrer(self, cle: str, valeur: Any, source: str) -> None:
        if cle in self.entrees:
            self.historique.append({"cle": cle, "ancien": dict(self.entrees[cle])})
        self.entrees[cle] = {"valeur": valeur, "source": source}
