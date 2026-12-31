"""
mec_apprentissage_actif_v43.py — MEC-LLM V43 : Boucle d'apprentissage actif
============================================================================
Met à jour une mémoire provisoire avec conservation de l'historique (pas d'effacement silencieux).
"""
from __future__ import annotations

from typing import Any


class MemoireActiveV43:
    def __init__(self) -> None:
        self.faits: dict[str, dict[str, Any]] = {}
        self.historique: list[dict[str, Any]] = []

    def mettre_a_jour(self, cle: str, valeur: Any, source: str) -> str:
        if cle in self.faits:
            self.historique.append({"cle": cle, "ancien": dict(self.faits[cle])})
            self.faits[cle] = {"valeur": valeur, "source": source, "statut": "REVISE"}
            return "REVISE"
        self.faits[cle] = {"valeur": valeur, "source": source, "statut": "PROVISOIRE"}
        return "AJOUTE"
