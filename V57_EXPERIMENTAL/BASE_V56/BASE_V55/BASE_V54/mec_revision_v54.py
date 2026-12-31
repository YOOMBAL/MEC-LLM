"""
M10 — mec_revision_v54.py
Contre-exemples et révision prudente d'hypothèses.
"""
from __future__ import annotations


class RevisionV54:
    def __init__(self) -> None:
        self.historique: list[dict] = []

    def tester_et_reviser(self, nom_hypothese: str, predictions_ok: bool, contre_exemple: str | None) -> dict:
        if predictions_ok and not contre_exemple:
            statut = "CONFIRMEE"
        else:
            statut = "REVISEE_OU_LIMITEE"
        entree = {
            "hypothese": nom_hypothese,
            "contre_exemple": contre_exemple,
            "statut": statut,
        }
        self.historique.append(entree)
        return entree
