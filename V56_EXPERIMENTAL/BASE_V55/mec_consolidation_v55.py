"""
M07 — mec_consolidation_v55.py
Consolidation de connaissances compatibles, préservation des divergences et historique.
"""
from __future__ import annotations

from mec_contradictions_documentaires_v55 import detecter_contradictions


class MemoireDocumentaireV55:
    def __init__(self) -> None:
        self.connaissances: list[dict] = []
        self.divergences: list[dict] = []
        self.historique: list[str] = []

    def consolider(self, nouvelles: list[dict]) -> dict:
        self.connaissances.extend(nouvelles)
        self.divergences = detecter_contradictions(self.connaissances)
        nb_reelles = sum(1 for d in self.divergences if d["type"] == "CONTRADICTION_REELLE")
        self.historique.append(f"Ajout de {len(nouvelles)} connaissances ; {nb_reelles} contradictions réelles.")
        return {
            "total_connaissances": len(self.connaissances),
            "total_divergences": len(self.divergences),
            "contradictions_reelles": nb_reelles,
        }
