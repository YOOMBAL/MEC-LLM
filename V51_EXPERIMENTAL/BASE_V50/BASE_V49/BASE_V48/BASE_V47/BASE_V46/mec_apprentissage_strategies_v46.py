"""
mec_apprentissage_strategies_v46.py — MEC-LLM V46 : Apprentissage de stratégies
================================================================================
"""
from __future__ import annotations

from typing import Any


def choisir_meilleure_strategie(stats: dict[str, dict[str, float]]) -> str:
    return max(stats, key=lambda k: stats[k].get("succes", 0.0) - 0.1 * stats[k].get("cout", 0.0))
