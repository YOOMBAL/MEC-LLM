"""
mec_information_v35.py — MEC-LLM V35 : Sélection des observations utiles
=========================================================================
Identifie les doublons inutiles et mesure le nombre d'hypothèses encore
compatibles (sans prétendre calculer une entropie formelle si non justifiée).
"""
from __future__ import annotations

from typing import Any


def hypotheses_actives(evaluations: dict[str, dict[str, Any]]) -> list[str]:
    return sorted(nom for nom, ev in evaluations.items() if ev["statut"] == "HYPOTHESE")


def est_observation_nouvelle(
    entree: dict[str, Any],
    deja_vues: list[dict[str, Any]],
) -> bool:
    cle = sorted(entree.items())
    return all(sorted(o["entree"].items()) != cle for o in deja_vues)
