"""
mec_lois_mathematiques_v50.py — MEC-LLM V50 : M04 Lois mathématiques
=====================================================================
Identifie suites arithmétiques, géométriques, quadratiques, cubiques ou INCONNU.
"""
from __future__ import annotations

from typing import Any


def identifier_loi(seq: list[float]) -> dict[str, Any]:
    if len(seq) < 3:
        return {"type": "INSUFFISANT", "prediction": None}
    d1 = [round(seq[i + 1] - seq[i], 6) for i in range(len(seq) - 1)]
    if len(set(d1)) == 1:
        return {"type": "ARITHMETIQUE", "pas": d1[0], "prediction": round(seq[-1] + d1[0], 6)}
    if all(x != 0 for x in seq[:-1]):
        r = [round(seq[i + 1] / seq[i], 6) for i in range(len(seq) - 1)]
        if len(set(r)) == 1:
            return {"type": "GEOMETRIQUE", "raison": r[0], "prediction": round(seq[-1] * r[0], 6)}
    d2 = [round(d1[i + 1] - d1[i], 6) for i in range(len(d1) - 1)]
    if d2 and len(set(d2)) == 1:
        prochain_d1 = d1[-1] + d2[0]
        return {"type": "QUADRATIQUE", "d2": d2[0], "prediction": round(seq[-1] + prochain_d1, 6)}
    if len(d2) >= 2:
        d3 = [round(d2[i + 1] - d2[i], 6) for i in range(len(d2) - 1)]
        if len(set(d3)) == 1:
            prochain_d2 = d2[-1] + d3[0]
            prochain_d1 = d1[-1] + prochain_d2
            return {"type": "CUBIQUE", "d3": d3[0], "prediction": round(seq[-1] + prochain_d1, 6)}
    return {"type": "INCONNU", "prediction": None}
