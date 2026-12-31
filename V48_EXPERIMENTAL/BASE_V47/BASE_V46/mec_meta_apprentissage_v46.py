"""
mec_meta_apprentissage_v46.py — MEC-LLM V46 : Méta-apprentissage contrôlé
==========================================================================
Ajuste les poids de sélection de stratégies de manière traçable et réversible.
"""
from __future__ import annotations

from typing import Any


class MetaApprentissageV46:
    def __init__(self) -> None:
        self.poids: dict[str, float] = {}
        self.historique: list[dict[str, float]] = []

    def ajuster(self, strategie: str, delta: float) -> float:
        self.historique.append(dict(self.poids))
        self.poids[strategie] = round(self.poids.get(strategie, 1.0) + delta, 4)
        return self.poids[strategie]

    def restaurer(self) -> bool:
        if not self.historique:
            return False
        self.poids = self.historique.pop()
        return True
