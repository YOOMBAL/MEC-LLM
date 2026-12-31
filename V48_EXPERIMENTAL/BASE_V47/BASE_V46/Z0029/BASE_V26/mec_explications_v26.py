"""
mec_explications_v26.py — MEC-LLM V26, Expérience E (Explication vérifiable)
=============================================================================
Auditeur indépendant d'explications.
Interdit :
  - les preuves inventées ;
  - les faits absents de la mémoire ;
  - les règles implicites non documentées.
"""
from __future__ import annotations

from typing import Any

from mec_acquisition_v26 import AcquisitionV26

REGLES_CONNUES = {
    "OBSERVATION_DIRECTE",
    "R1_TRANSITIVITE_EST_UN",
    "R2_HERITAGE_PROPRIETE_DESCENDANT",
    "R3_INSTANCIATION_REGLE_EXPLICITE",
    "R5_NEGATION_BLOQUE",
    "R6_IDENTITE_SYMETRIE",
    "R7_HERITAGE_NEGATION_REGLE",
    "R8_IDENTITE_TRANSITIVITE",
    "DETECTION_POLYSEMIE",
    "AUCUNE",
}


def verifier_explication(acq: AcquisitionV26, reponse: dict[str, Any]) -> dict[str, Any]:
    """Vérifie qu'une réponse est strictement justifiée par des faits existants."""
    anomalies: list[str] = []
    regle = reponse.get("regle", "")
    premices = reponse.get("premices", [])
    statut = reponse.get("statut", "")

    if regle not in REGLES_CONNUES:
        anomalies.append(f"regle inconnue ou non documentee: {regle}")

    if statut in ("ACQUIS", "DEDUIT", "CONTREDIT") and not premices:
        anomalies.append(f"statut {statut} sans aucune premisse tracable")

    ids_memoire = {f.id for f in acq.moteur.memoire.tous()}
    for pid in premices:
        if pid not in ids_memoire:
            anomalies.append(f"premisse absente de la memoire: {pid}")

    return {
        "valide": len(anomalies) == 0,
        "anomalies": anomalies,
        "regle": regle,
        "nb_premices": len(premices),
    }
