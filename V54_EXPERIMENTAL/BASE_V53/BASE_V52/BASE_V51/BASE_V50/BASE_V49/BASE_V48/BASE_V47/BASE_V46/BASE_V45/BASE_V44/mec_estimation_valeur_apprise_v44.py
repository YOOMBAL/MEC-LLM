"""
mec_estimation_valeur_apprise_v44.py — MEC-LLM V44 : Valeur réelle vs estimée
==============================================================================
Enregistre chaque expérience de questionnement et distingue information nouvelle,
information utile et information qui améliore réellement la résolution.
"""
from __future__ import annotations

from typing import Any


def evaluer_experience(
    question: str,
    gain_estime: float,
    gain_observe: float,
    cout_estime: float,
    cout_reel: float,
    resout_probleme: bool,
) -> dict[str, Any]:
    return {
        "question": question,
        "gain_estime": gain_estime,
        "gain_observe": gain_observe,
        "erreur_gain": round(gain_observe - gain_estime, 4),
        "cout_estime": cout_estime,
        "cout_reel": cout_reel,
        "resout_probleme": resout_probleme,
        "utile": gain_observe > 0 and resout_probleme,
    }
