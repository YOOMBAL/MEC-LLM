"""
mec_detection_lacunes_v43.py — MEC-LLM V43 : Détection automatique des lacunes
===============================================================================
Compare les informations nécessaires à un problème avec celles réellement disponibles.
"""
from __future__ import annotations

from typing import Any


def detecter_lacunes(necessaires: list[str], connues: dict[str, Any]) -> dict[str, Any]:
    presentes = [k for k in necessaires if k in connues]
    manquantes = [k for k in necessaires if k not in connues]
    return {
        "connues": presentes,
        "manquantes": manquantes,
        "complet": len(manquantes) == 0,
    }
