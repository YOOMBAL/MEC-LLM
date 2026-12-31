"""
M11 — mec_reponse_documentaire_v55.py
Génération de réponses justifiées avec citation des sources et abstention si insuffisant.
"""
from __future__ import annotations


def repondre_avec_preuves(cle: str, connaissances: list[dict], divergences: list[dict]) -> dict:
    divs = [d for d in divergences if d.get("cle") == cle and d.get("type") == "CONTRADICTION_REELLE"]
    if divs:
        return {
            "statut": "ABSTENTION_CONTRADICTION",
            "reponse": f"Contradiction réelle détectée sur '{cle}' entre les sources {divs[0]['sources']}.",
            "sources": divs[0]["sources"],
        }
    faits = [k for k in connaissances if k.get("cle") == cle and k.get("statut_validation") == "FAIT_VALIDE"]
    if not faits:
        return {
            "statut": "ABSTENTION_NON_SOURCE",
            "reponse": f"Aucun fait validé ne permet de répondre sur '{cle}'.",
            "sources": [],
        }
    return {
        "statut": "REPONSE_JUSTIFIEE",
        "reponse": f"{cle} = {faits[0]['valeur']} (source : {faits[0]['doc_id']}).",
        "sources": [faits[0]["doc_id"]],
        "passage": faits[0]["passage"],
    }
