"""
mec_estimateur_contextuel_v45.py — MEC-LLM V45 : Estimateur contextuel multivariable
=====================================================================================
Combine plusieurs caractéristiques (incertitude, qualité source, preuves, complexité,
contre-exemples) et signale HORS_DISTRIBUTION si le contexte est atypique.
"""
from __future__ import annotations

from typing import Any


def estimer_contexte(features: dict[str, float]) -> dict[str, Any]:
    incertitude = float(features.get("incertitude", 0.5))
    qualite_src = float(features.get("qualite_source", 0.5))
    nb_preuves = float(features.get("nb_preuves", 0.0))
    contre_ex = float(features.get("contre_exemples", 0.0))
    complexite = float(features.get("complexite", 0.5))

    if features.get("hors_distribution", False) or nb_preuves == 0 and qualite_src < 0.2:
        return {
            "statut": "HORS_DISTRIBUTION",
            "gain_attendu": None,
            "risque_erreur": 1.0,
            "fiable": False,
        }

    gain = max(0.0, min(1.0, 0.5 * incertitude + 0.4 * qualite_src + 0.05 * min(nb_preuves, 4) - 0.1 * contre_ex))
    risque = max(0.0, min(1.0, 0.4 * complexite + 0.3 * contre_ex + 0.3 * (1.0 - qualite_src)))
    return {
        "statut": "ESTIME",
        "gain_attendu": round(gain, 4),
        "cout_estime": round(0.2 + 0.6 * complexite, 4),
        "probabilite_reussite": round(max(0.0, 1.0 - risque), 4),
        "risque_erreur": round(risque, 4),
        "fiable": risque < 0.6,
    }
