"""
mec_questionnement_actif_v43.py — MEC-LLM V43 : Génération de questions utiles
===============================================================================
Formule des questions ciblées sur les lacunes réelles sans redondance.
"""
from __future__ import annotations

from typing import Any


def generer_questions(manquantes: list[str], deja_posees: set[str] | None = None) -> list[dict[str, Any]]:
    deja = deja_posees or set()
    qs: list[dict[str, Any]] = []
    for i, m in enumerate(manquantes, start=1):
        if m in deja:
            continue
        qs.append({
            "id": f"Q{i}",
            "cible": m,
            "texte": f"Quelle est la valeur ou la précision concernant « {m} » ?",
            "raison": f"réduire l'incertitude sur la lacune '{m}'",
        })
    return qs
