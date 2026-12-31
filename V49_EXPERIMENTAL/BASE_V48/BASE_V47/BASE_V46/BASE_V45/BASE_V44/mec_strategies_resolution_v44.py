"""
mec_strategies_resolution_v44.py — MEC-LLM V44 : Comparaison des stratégies
============================================================================
Choisit la stratégie ayant le meilleur ratio (taux de succès - coût normalisé).
"""
from __future__ import annotations

from typing import Any

from mec_memoire_strategies_v44 import MemoireStrategiesV44


def choisir_strategie(mem: MemoireStrategiesV44, candidates: list[str], couts: dict[str, float]) -> str:
    return max(candidates, key=lambda s: mem.taux_succes(s) - 0.1 * couts.get(s, 1.0))
