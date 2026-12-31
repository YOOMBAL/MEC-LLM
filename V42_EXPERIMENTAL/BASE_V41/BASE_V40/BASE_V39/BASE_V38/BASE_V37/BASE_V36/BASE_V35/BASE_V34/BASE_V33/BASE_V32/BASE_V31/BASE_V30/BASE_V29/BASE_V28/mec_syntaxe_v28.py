"""
mec_syntaxe_v28.py — MEC-LLM V28, Axes B, E, F : Syntaxe complexe, temps, conditions
=====================================================================================
Distingue explicitement :
  - fait affirmé (statut_epistemique='AFFIRME')
  - fait conditionnel ('CONDITIONNEL' — jamais promu en fait acquis)
  - hypothèse ('HYPOTHESE')
  - relation causale ('parce que', 'puisque', 'car')
  - concession / exception ('bien que', 'malgré', 'mais', 'cependant', 'sauf')
  - repère temporel ('avant', 'après', 'pendant', 'depuis', 'en YYYY')
"""
from __future__ import annotations

import re
from typing import Any


def analyser_phrase_complexe(phrase: str, phrase_id: str = "") -> dict[str, Any]:
    """Analyse syntaxique et épistémique d'une phrase française complexe."""
    brute = phrase.strip()
    p = brute.rstrip(".!?").strip()
    p_min = p.lower()

    res: dict[str, Any] = {
        "phrase_id": phrase_id,
        "texte": brute,
        "statut_epistemique": "AFFIRME",
        "negation": False,
        "condition": None,
        "consequence": None,
        "cause": None,
        "concession": None,
        "exception": None,
        "relative": None,
        "marqueur_temporel": None,
        "annee": None,
        "propositions": [p],
    }

    # Marqueur temporel / année
    m_annee = re.search(r"\b(19\d{2}|20\d{2})\b", p_min)
    if m_annee:
        res["annee"] = int(m_annee.group(1))
    for mt in ("avant", "après", "apres", "pendant", "simultanément", "depuis", "jusqu'à", "jusqu'a"):
        if re.search(rf"\b{mt}\b", p_min):
            res["marqueur_temporel"] = mt
            break

    # Négation simple ou complexe
    if re.search(r"\b(ne\s+\w+\s+pas|n'[\wéèêë]+\s+pas|ne\s+\w+\s+plus|jamais|aucun|aucune)\b", p_min):
        res["negation"] = True

    # Conditionnelle : "Si X, alors Y" / "Si X, Y" / "à condition que"
    m_si = re.match(r"^si\s+(.+?),\s*(?:alors\s+)?(.+)$", p_min)
    if m_si:
        res["statut_epistemique"] = "CONDITIONNEL"
        res["condition"] = m_si.group(1).strip()
        res["consequence"] = m_si.group(2).strip()
        res["propositions"] = [res["condition"], res["consequence"]]
        return res

    if "à condition que" in p_min or "a condition que" in p_min:
        parts = re.split(r"\b(?:à|a) condition que\b", p_min, maxsplit=1)
        res["statut_epistemique"] = "CONDITIONNEL"
        res["consequence"] = parts[0].strip()
        res["condition"] = parts[1].strip()
        res["propositions"] = [res["condition"], res["consequence"]]
        return res

    # Causale : parce que / puisque / car
    for mc in ("parce que", "puisque", "car"):
        if f" {mc} " in p_min:
            parts = p_min.split(f" {mc} ", 1)
            res["consequence"] = parts[0].strip()
            res["cause"] = parts[1].strip()
            res["propositions"] = [parts[0].strip(), parts[1].strip()]
            break

    # Concession / exception : bien que / malgré / sauf / excepté / mais / cependant
    for ex in ("sauf", "excepté", "excepte"):
        if re.search(rf"\b{ex}\b", p_min):
            parts = re.split(rf"\b{ex}\b", p_min, maxsplit=1)
            res["exception"] = parts[1].strip()
            res["propositions"] = [parts[0].strip(), parts[1].strip()]
            break

    for conc in ("bien que", "malgré", "malgre", "cependant", "mais"):
        if re.search(rf"\b{conc}\b", p_min):
            parts = re.split(rf"\b{conc}\b", p_min, maxsplit=1)
            res["concession"] = parts[1].strip() if len(parts) > 1 else parts[0].strip()
            break

    # Relative : qui / que / dont / lequel
    m_rel = re.search(r"\b(qui|que|dont|lequel|laquelle)\b\s+(.+)$", p_min)
    if m_rel:
        res["relative"] = {"pronom": m_rel.group(1), "clause": m_rel.group(2).strip()}

    return res
