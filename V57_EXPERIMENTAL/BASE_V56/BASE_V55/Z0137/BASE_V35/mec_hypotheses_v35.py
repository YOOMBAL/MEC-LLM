"""
mec_hypotheses_v35.py — MEC-LLM V35 : Construction des hypothèses concurrentes
===============================================================================
Maintient des hypothèses explicites avec leur statut (HYPOTHESE, REFUTEE,
CONFIRMEE_PERIMETRE), leurs justifications et leurs critères de réfutation.
Empêche toute promotion automatique en fait établi universel.
"""
from __future__ import annotations

from typing import Any, Callable


def evaluer_hypotheses(
    hypotheses: dict[str, Callable[[dict[str, Any]], bool]],
    observations: list[dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    resultats: dict[str, dict[str, Any]] = {}
    for nom, fn in hypotheses.items():
        conformes = 0
        contre_exemples: list[dict[str, Any]] = []
        for o in observations:
            if bool(fn(o["entree"])) == bool(o["sortie"]):
                conformes += 1
            else:
                contre_exemples.append(o["entree"])
        statut = "REFUTEE" if contre_exemples else "HYPOTHESE"
        resultats[nom] = {
            "nom": nom,
            "statut": statut,
            "conformes": conformes,
            "contre_exemples": contre_exemples,
            "universelle": False,
        }
    return resultats
