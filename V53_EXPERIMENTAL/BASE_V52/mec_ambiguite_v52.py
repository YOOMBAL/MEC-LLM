"""
M09 — mec_ambiguite_v52.py
Classification épistémique du problème : CLAIR, AMBIGU, INCOMPLET, CONTRADICTOIRE, SOUS_DETERMINE.
"""
from __future__ import annotations


def classifier_statut_probleme(rep: dict, fidelite: dict, solution: dict) -> dict:
    if fidelite.get("contradictoire") or solution.get("statut") == "CONTRADICTOIRE":
        return {"classe": "CONTRADICTOIRE", "message": "Contraintes incompatibles détectées."}
    if solution.get("statut") == "AMBIGU_UNITES":
        return {"classe": "AMBIGU", "message": solution.get("motif", "Unités ambiguës.")}
    if rep.get("intentions_alternatives"):
        return {"classe": "AMBIGU", "message": f"Plusieurs intentions possibles : {[rep['objectif']] + rep['intentions_alternatives']}."}
    if rep.get("statut_formalisation") == "INCOMPLETE" or rep.get("objectif") == "INCONNUE":
        return {"classe": "INCOMPLET", "message": "Intention ou informations insuffisantes pour formaliser."}
    if solution.get("statut") == "SOUS_DETERMINE":
        return {"classe": "SOUS_DETERMINE", "message": solution.get("motif", "Informations manquantes.")}
    return {"classe": "CLAIR", "message": "Problème formalisé et résolu sans ambiguïté détectée."}
