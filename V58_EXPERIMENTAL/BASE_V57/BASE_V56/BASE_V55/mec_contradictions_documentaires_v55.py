"""
M06 — mec_contradictions_documentaires_v55.py
Détection des contradictions entre connaissances, en distinguant
contradiction réelle vs différence de date/contexte.
"""
from __future__ import annotations


def detecter_contradictions(connaissances: list[dict]) -> list[dict]:
    contradictions: list[dict] = []
    par_cle: dict[str, list[dict]] = {}
    for k in connaissances:
        if k.get("cle"):
            par_cle.setdefault(k["cle"], []).append(k)

    for cle, items in par_cle.items():
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                a, b = items[i], items[j]
                if a.get("valeur") != b.get("valeur"):
                    if a.get("date_contexte") and b.get("date_contexte") and a["date_contexte"] != b["date_contexte"]:
                        contradictions.append({
                            "type": "DIFFERENCE_TEMPORELLE",
                            "cle": cle,
                            "sources": [a["doc_id"], b["doc_id"]],
                            "valeurs": [a["valeur"], b["valeur"]],
                            "dates": [a["date_contexte"], b["date_contexte"]],
                        })
                    else:
                        contradictions.append({
                            "type": "CONTRADICTION_REELLE",
                            "cle": cle,
                            "sources": [a["doc_id"], b["doc_id"]],
                            "valeurs": [a["valeur"], b["valeur"]],
                        })
    return contradictions
