"""
M10 — mec_apprentissage_semantique_v53.py
Proposition et validation prudente d'hypothèses de correspondance sémantique.
Toute règle reste HYPOTHESE jusqu'à validation sans contre-exemple.
"""
from __future__ import annotations


class ApprentissageSemantiqueV53:
    def __init__(self) -> None:
        self.hypotheses: list[dict] = []

    def proposer(self, expression: str, operateur_cible: str, exemples_ok: int, contre_exemples: int) -> dict:
        statut = "VALIDEE" if (exemples_ok >= 2 and contre_exemples == 0) else ("REJETEE" if contre_exemples > 0 else "HYPOTHESE")
        h = {
            "expression": expression,
            "operateur_cible": operateur_cible,
            "exemples_ok": exemples_ok,
            "contre_exemples": contre_exemples,
            "statut": statut,
        }
        self.hypotheses.append(h)
        return h
