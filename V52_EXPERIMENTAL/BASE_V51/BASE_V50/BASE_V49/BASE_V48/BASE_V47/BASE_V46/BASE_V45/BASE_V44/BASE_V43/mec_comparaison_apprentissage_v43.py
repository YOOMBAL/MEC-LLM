"""
mec_comparaison_apprentissage_v43.py — MEC-LLM V43 : Actif vs Passif à budget égal
=================================================================================
Compare une sélection passive (ordre fixe) et une sélection active (gain informationnel)
avec le même budget de questions.
"""
from __future__ import annotations

from typing import Any


def comparer_actif_passif(
    sources: list[dict[str, Any]],
    cibles_utiles: set[str],
    budget: int,
) -> dict[str, Any]:
    passif = sources[:budget]
    actif = sorted(sources, key=lambda s: float(s.get("gain", 0.0)) - float(s.get("cout", 0.0)), reverse=True)[:budget]
    score_passif = sum(1 for s in passif if s["cle"] in cibles_utiles)
    score_actif = sum(1 for s in actif if s["cle"] in cibles_utiles)
    return {
        "budget": budget,
        "score_passif": score_passif,
        "score_actif": score_actif,
        "gain_actif": score_actif - score_passif,
    }
