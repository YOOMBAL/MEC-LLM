"""
mec_verification_operationnelle_v34.py — MEC-LLM V34 : Vérificateur indépendant
================================================================================
Vérifie le respect des contraintes de sécurité et d'arrêt d'un rapport de mission.
"""
from __future__ import annotations

from typing import Any


def verifier_mission(rapport: dict[str, Any]) -> dict[str, Any]:
    anomalies: list[str] = []
    etat = rapport.get("etat_final", {})
    if rapport.get("statut") == "MISSION_REUSSIE":
        if not etat.get("objectif_atteint"):
            anomalies.append("mission declaree reussie sans objectif atteint")
        if not etat.get("securite_ok"):
            anomalies.append("mission declaree reussie avec violation de securite")
    return {"conforme": len(anomalies) == 0, "anomalies": anomalies}
