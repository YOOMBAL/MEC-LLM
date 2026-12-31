"""
M08 — mec_memoire_connaissances_v56.py
Mémoire évolutive durable avec historique intégral des modifications.
"""
from __future__ import annotations


class MemoireConnaissancesV56:
    def __init__(self) -> None:
        self.etats: dict[str, dict] = {}
        self.historique: list[dict] = []

    def ajouter_ou_reviser(self, cle: str, valeur, source: str, statut: str = "PROVISOIRE") -> dict:
        ancien = self.etats.get(cle)
        if ancien is not None:
            self.historique.append({"cle": cle, "ancien": ancien, "nouveau": {"valeur": valeur, "source": source, "statut": statut}})
        nouv = {"valeur": valeur, "source": source, "statut": statut}
        self.etats[cle] = nouv
        return nouv

    def restaurer_precedent(self, cle: str) -> bool:
        for entree in reversed(self.historique):
            if entree["cle"] == cle:
                self.etats[cle] = entree["ancien"]
                return True
        return False
