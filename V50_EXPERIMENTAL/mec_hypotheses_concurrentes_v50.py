"""
mec_hypotheses_concurrentes_v50.py — MEC-LLM V50 : M02 Hypothèses & M03 Sélection
==================================================================================
"""
from __future__ import annotations

from typing import Any


def proposer_hypotheses_sequence(seq: list[float]) -> list[dict[str, Any]]:
    hyps: list[dict[str, Any]] = []
    if len(seq) >= 3:
        d1 = [round(seq[i + 1] - seq[i], 6) for i in range(len(seq) - 1)]
        if len(set(d1)) == 1:
            hyps.append({"nom": "arithmetique", "param": d1[0], "complexite": 1, "statut": "HYPOTHESE"})
            if seq[0] == d1[0]:
                hyps.append({"nom": "multiple_indice", "param": d1[0], "complexite": 1, "statut": "HYPOTHESE"})
        if all(x != 0 for x in seq[:-1]):
            r = [round(seq[i + 1] / seq[i], 6) for i in range(len(seq) - 1)]
            if len(set(r)) == 1:
                hyps.append({"nom": "geometrique", "param": r[0], "complexite": 1, "statut": "HYPOTHESE"})
        d2 = [round(d1[i + 1] - d1[i], 6) for i in range(len(d1) - 1)]
        if len(set(d2)) == 1 and d2[0] != 0:
            hyps.append({"nom": "quadratique", "param": d2[0], "complexite": 2, "statut": "HYPOTHESE"})
    return hyps


def selectionner_plus_simple(hyps: list[dict[str, Any]]) -> dict[str, Any] | None:
    if not hyps:
        return None
    return min(hyps, key=lambda h: h.get("complexite", 99))
