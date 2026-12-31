"""
M09 — mec_consolidation_principes_v58.py
Mémoire de principes expérimentaux avec origine et historique.
"""
from __future__ import annotations


class MemoirePrincipesV58:
    def __init__(self) -> None:
        self.principes: dict[str, dict] = {}

    def enregistrer(self, pid: str, formule: str, domaine: str, statut: str = "CORROBORE_SIMULATION") -> dict:
        p = {"id": pid, "formule": formule, "domaine": domaine, "statut": statut}
        self.principes[pid] = p
        return p
