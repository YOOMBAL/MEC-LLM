"""
M10 — mec_raisonnement_documentaire_v55.py
Raisonnement documentaire traçable à partir de faits validés uniquement.
"""
from __future__ import annotations


def deduire_somme_sources(connaissances: list[dict], cle_a: str, cle_b: str) -> dict:
    fa = [k for k in connaissances if k.get("cle") == cle_a and k.get("statut_validation") == "FAIT_VALIDE"]
    fb = [k for k in connaissances if k.get("cle") == cle_b and k.get("statut_validation") == "FAIT_VALIDE"]
    if not fa or not fb:
        return {"statut": "ABSTENTION_PREMISSE_MANQUANTE", "resultat": None, "sources": []}
    va, vb = fa[0]["valeur"], fb[0]["valeur"]
    return {
        "statut": "DEDUIT",
        "resultat": va + vb,
        "type": "DEDUCTION_NON_OBSERVEE",
        "sources": [fa[0]["doc_id"], fb[0]["doc_id"]],
        "passages": [fa[0]["passage"], fb[0]["passage"]],
    }
