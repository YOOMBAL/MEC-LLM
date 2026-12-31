"""
M05 — mec_fiabilite_sources_v56.py
Évaluation explicite des sources (sans confondre réputation et vérité automatique).
"""
from __future__ import annotations


def evaluer_source(origine: str, auteur: str, date: str, corroboree: bool = False, contestee: bool = False) -> dict:
    if contestee:
        statut = "SOURCE_CONTESTEE"
    elif corroboree and origine and auteur and date:
        statut = "SOURCE_CORROBOREE"
    elif origine and auteur and date:
        statut = "SOURCE_IDENTIFIEE"
    elif not origine and not auteur:
        statut = "SOURCE_NON_IDENTIFIEE"
    else:
        statut = "SOURCE_INSUFFISANTE"
    return {"origine": origine, "auteur": auteur, "date": date, "statut": statut}
