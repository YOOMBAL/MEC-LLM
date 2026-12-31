"""
M03 — mec_classification_epistemique_v55.py
Distinction FAIT_EXPLICITE, OPINION, HYPOTHESE, ESTIMATION, QUESTION, INFORMATION_INCOMPLETE.
"""
from __future__ import annotations


def classifier_phrase(texte: str) -> str:
    t = (texte or "").strip()
    tl = t.lower()
    if not t:
        return "INFORMATION_INCOMPLETE"
    if t.endswith("?"):
        return "QUESTION"
    if any(k in tl for k in ("peut-être", "hypothèse", "hypothese", "supposons", "si ", "il se pourrait", "pourrait")):
        return "HYPOTHESE"
    if any(k in tl for k in ("je pense", "selon moi", "à mon avis", "a mon avis", "estime que", "crois que", "meilleur", "pire")):
        return "OPINION"
    if any(k in tl for k in ("environ", "approximativement", "à peu près", "a peu pres", "estimation")):
        return "ESTIMATION"
    if any(k in tl for k in ("donc", "par conséquent", "par consequent", "en conclusion")):
        return "CONCLUSION"
    return "FAIT_EXPLICITE"
