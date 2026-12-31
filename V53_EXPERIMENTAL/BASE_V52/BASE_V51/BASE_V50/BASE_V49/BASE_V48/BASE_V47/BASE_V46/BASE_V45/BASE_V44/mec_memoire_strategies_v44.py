"""
mec_memoire_strategies_v44.py — MEC-LLM V44 : Mémoire des stratégies
=====================================================================
Sépare la mémoire des expériences de résolution de la mémoire des connaissances.
"""
from __future__ import annotations

from typing import Any


class MemoireStrategiesV44:
    def __init__(self) -> None:
        self.experiences: list[dict[str, Any]] = []

    def enregistrer(self, probleme_type: str, strategie: str, succes: bool, cout: float) -> None:
        self.experiences.append({
            "probleme_type": probleme_type,
            "strategie": strategie,
            "succes": succes,
            "cout": cout,
        })

    def taux_succes(self, strategie: str) -> float:
        exps = [e for e in self.experiences if e["strategie"] == strategie]
        if not exps:
            return 0.0
        return round(sum(1 for e in exps if e["succes"]) / len(exps), 4)
