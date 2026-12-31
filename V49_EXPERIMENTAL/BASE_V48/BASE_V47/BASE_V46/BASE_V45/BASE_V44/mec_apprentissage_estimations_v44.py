"""
mec_apprentissage_estimations_v44.py — MEC-LLM V44 : Apprentissage des estimations
===================================================================================
Ajuste une estimation de gain à partir de l'historique observé (moyenne mobile)
avec versioning des paramètres appris.
"""
from __future__ import annotations

from typing import Any


class EstimateurApprisV44:
    def __init__(self, biais_initial: float = 0.0) -> None:
        self.biais = biais_initial
        self.historique_versions: list[float] = [biais_initial]

    def predire(self, gain_brut: float) -> float:
        return round(max(0.0, min(1.0, gain_brut + self.biais)), 4)

    def apprendre(self, gain_brut: float, gain_observe: float, taux: float = 0.5) -> float:
        erreur = gain_observe - self.predire(gain_brut)
        self.biais = round(self.biais + taux * erreur, 4)
        self.historique_versions.append(self.biais)
        return self.biais
