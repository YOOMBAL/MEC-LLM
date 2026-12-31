"""
mec_intentions_v38.py — MEC-LLM V38 : Compréhension des intentions
==================================================================
Détecte une ou plusieurs intentions dans un message français.
"""
from __future__ import annotations

import re
from typing import Any


def detecter_intentions(message: str) -> dict[str, Any]:
    m = message.strip()
    m_min = m.lower()
    intentions: list[str] = []

    if m.endswith("?") or re.match(r"^(quel|quelle|quels|quelles|pourquoi|comment|qui|où|ou|est-ce)\b", m_min):
        intentions.append("QUESTION")
    if re.search(r"\b(explique|pourquoi|comment)\b", m_min):
        intentions.append("DEMANDE_EXPLICATION")
    if re.search(r"\b(non|en fait|plutôt|plutot|corrige|rectifie|pas .+ mais)\b", m_min):
        intentions.append("CORRECTION")
    if re.search(r"\b(oui|d'accord|exactement|je confirme)\b", m_min):
        intentions.append("CONFIRMATION")
    if re.search(r"\b(ne\s+\w+\s+pas|n'[\wéèêë]+\s+pas|refuse|jamais)\b", m_min):
        intentions.append("NEGATION")
    if re.search(r"\b(peut-être|peut-etre|je ne sais pas|incertain|probable)\b", m_min):
        intentions.append("INCERTITUDE")
    if not intentions:
        intentions.append("AFFIRMATION")

    return {"message": m, "intentions": intentions, "multiple": len(intentions) > 1}
