"""
mec_hypotheses_v49.py — MEC-LLM V49 : M07 Formation & réfutation d'hypothèses
==============================================================================
"""
from __future__ import annotations

from typing import Any


def tester_hypothese_additive(pas: float, seq_test: list[float]) -> dict[str, Any]:
    for i in range(len(seq_test) - 1):
        if round(seq_test[i + 1] - seq_test[i], 4) != pas:
            return {
                "statut": "REFUTEE",
                "contre_exemple": (seq_test[i], seq_test[i + 1]),
                "historique_conserve": True,
            }
    return {"statut": "NON_REFUTEE", "contre_exemple": None, "historique_conserve": True}
