"""
mec_comparaison_modeles_v45.py — MEC-LLM V45 : Comparaison A/B/C/D
===================================================================
"""
from __future__ import annotations

from typing import Any


def comparer_approches(scores: dict[str, float]) -> dict[str, Any]:
    meilleure = max(scores, key=lambda k: scores[k])
    return {"scores": dict(scores), "meilleure": meilleure}
