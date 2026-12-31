"""
M04 — mec_conditions_v53.py
Identification des conditions et exceptions (implication, nécessaire, suffisante, exception).
"""
from __future__ import annotations


def analyser_conditions(texte: str) -> dict:
    tl = (texte or "").lower()
    relations: list[str] = []
    if "seulement si" in tl or "uniquement lorsque" in tl or "uniquement si" in tl:
        relations.append("CONDITION_NECESSAIRE")
    elif "à condition que" in tl or "a condition que" in tl or "si " in tl:
        relations.append("CONDITION_SUFFISANTE")
    if "sauf si" in tl or "à moins que" in tl or "a moins que" in tl:
        relations.append("CONDITION_EXCLUSIVE")
    if "sauf" in tl or "excepté" in tl or "hormis" in tl:
        relations.append("EXCEPTION")
    if "même si" in tl or "meme si" in tl:
        relations.append("CONCESSION")
    return {"presente": bool(relations), "relations": relations}
