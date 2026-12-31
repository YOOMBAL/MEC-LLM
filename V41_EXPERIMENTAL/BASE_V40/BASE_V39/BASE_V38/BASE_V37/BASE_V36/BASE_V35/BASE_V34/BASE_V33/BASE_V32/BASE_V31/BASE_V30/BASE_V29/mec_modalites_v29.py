"""
mec_modalites_v29.py — MEC-LLM V29 : Classification épistémique
================================================================
Catégories : FAIT, OPINION, HYPOTHESE, ARGUMENT, CONCLUSION.
Interdit toute promotion automatique d'une opinion ou hypothèse en fait établi.
"""
from __future__ import annotations

import re
from typing import Any


def classifier_modalite(
    texte: str,
    provenance: str,
    annee: int | None = None,
) -> dict[str, Any]:
    """Classe un énoncé français selon sa nature épistémique."""
    t = texte.strip()
    t_min = t.lower()

    modalite = "FAIT"
    indice = None
    verifie = True

    if re.search(r"\b(donc|par conséquent|par consequent|en conclusion|ainsi)\b", t_min):
        modalite = "CONCLUSION"
        indice = "connecteur conclusif"
        verifie = False
    elif re.search(r"\b(parce que|car|puisque|en raison de|étant donné)\b", t_min):
        modalite = "ARGUMENT"
        indice = "connecteur justificatif"
        verifie = False
    elif re.search(r"\b(je pense|selon moi|à mon avis|estime|semble|paraît|parait|meilleur|préférable|preferable)\b", t_min):
        modalite = "OPINION"
        indice = "marqueur subjectif"
        verifie = False
    elif re.search(r"\b(peut-être|peut-etre|probablement|si\b|pourrait|hypothèse|hypothese|suppose)\b", t_min):
        modalite = "HYPOTHESE"
        indice = "marqueur hypothetique"
        verifie = False

    return {
        "texte": t,
        "provenance": provenance,
        "modalite": modalite,
        "verifie": verifie,
        "peut_devenir_fait_auto": False,
        "indice": indice,
        "annee": annee,
    }
