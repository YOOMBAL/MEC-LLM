"""
mec_contexte_conversationnel_v38.py — MEC-LLM V38 : Contexte conversationnel
=============================================================================
Mémoire distincte des échanges successifs, avec suivi de sujet et d'obsolescence.
"""
from __future__ import annotations

from typing import Any


class ContexteConversationnelV38:
    def __init__(self) -> None:
        self.tours: list[dict[str, Any]] = []
        self.faits_dialogue: dict[str, dict[str, Any]] = {}
        self.sujet_courant: str | None = None

    def ajouter_tour(self, locuteur: str, message: str, sujet: str | None = None) -> dict[str, Any]:
        tour_id = len(self.tours) + 1
        changement = (sujet is not None and self.sujet_courant is not None and sujet != self.sujet_courant)
        if sujet is not None:
            self.sujet_courant = sujet
        entree = {"tour_id": tour_id, "locuteur": locuteur, "message": message,
                  "sujet": self.sujet_courant, "changement_sujet": changement}
        self.tours.append(entree)
        return entree

    def memoriser_fait(self, cle: str, valeur: Any, tour_id: int) -> None:
        ancien = self.faits_dialogue.get(cle)
        historique = list(ancien["historique"]) if ancien else []
        if ancien:
            historique.append({"valeur": ancien["valeur"], "tour_id": ancien["tour_id"], "statut": "OBSOLETE"})
        self.faits_dialogue[cle] = {"valeur": valeur, "tour_id": tour_id, "historique": historique}

    def retrouver_fait(self, cle: str) -> dict[str, Any] | None:
        return self.faits_dialogue.get(cle)
