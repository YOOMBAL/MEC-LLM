"""
M02 — mec_hypotheses_v58.py
Génération d'hypothèses concurrentes compatibles avec les observations initiales.
"""
from __future__ import annotations


def generer_hypotheses_concurrentes(points: list[tuple[float, float]]) -> list[dict]:
    if not points:
        return []
    hyps = [
        {"id": "H_LINEAIRE", "type": "LINEAIRE", "statut": "CANDIDATE"},
        {"id": "H_QUADRATIQUE", "type": "QUADRATIQUE", "statut": "CANDIDATE"},
    ]
    return hyps
