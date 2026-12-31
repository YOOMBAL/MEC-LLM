"""
M09 — mec_fidelite_v53.py
Contrôle de fidélité sémantique renforcé : détecte les représentations corrompues
(contrainte oubliée, inversion de borne, mauvaise unité, mauvaise portée, perte d'exception).
"""
from __future__ import annotations

from mec_normalisation_v53 import normaliser_enonce


def verifier_fidelite_v53(texte: str, rep_candidate: dict) -> dict:
    ref = normaliser_enonce(texte, source_id="ref_fidelite")
    c_ref = ref["contraintes"]
    c_cand = rep_candidate.get("contraintes", [])
    anomalies: list[str] = []

    if len(c_cand) < len(c_ref):
        anomalies.append("CONTRAINTE_OUBLIEE")
    elif len(c_cand) > len(c_ref):
        anomalies.append("CONTRAINTE_AJOUTEE")

    for r, c in zip(c_ref, c_cand):
        if r["operateur"] != c.get("operateur"):
            anomalies.append("INVERSION_OU_ERREUR_OPERATEUR")
        if r["valeur"] != c.get("valeur"):
            anomalies.append("ERREUR_VALEUR")
        if r["unite"] != c.get("unite"):
            anomalies.append("MAUVAISE_UNITE")
        if r["portee"] != c.get("portee"):
            anomalies.append("MAUVAISE_PORTEE")

    if ref["conditions"]["presente"] and not rep_candidate.get("conditions", {}).get("presente"):
        anomalies.append("PERTE_CONDITION_OU_EXCEPTION")

    return {
        "fidele": len(anomalies) == 0,
        "anomalies": sorted(set(anomalies)),
    }
