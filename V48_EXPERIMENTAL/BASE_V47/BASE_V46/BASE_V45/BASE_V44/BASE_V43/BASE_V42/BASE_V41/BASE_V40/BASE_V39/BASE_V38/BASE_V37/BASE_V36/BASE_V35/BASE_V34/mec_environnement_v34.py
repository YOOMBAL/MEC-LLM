"""
mec_environnement_v34.py — MEC-LLM V34 : Environnement simulé dynamique
========================================================================
Seul détenteur de l'état réel caché (attributs privés `__`).
Le moteur ne reçoit que le résultat observable retourné par `observer()`
et `executer_action()`.
"""
from __future__ import annotations

from typing import Any


class EnvironnementDynamiqueV34:
    def __init__(
        self,
        nom: str,
        budget: int,
        delai_max: int,
        objectif: int,
        actions_disponibles: list[dict[str, Any]],
        incidents: dict[int, dict[str, Any]] | None = None,
    ) -> None:
        self.nom = nom
        self.__budget = budget
        self.__delai_max = delai_max
        self.__temps = 0
        self.__progres = 0
        self.__objectif = objectif
        self.__actions = {a["id"]: dict(a) for a in actions_disponibles}
        self.__incidents = dict(incidents or {})
        self.__indisponibles: set[str] = set()
        self.__securite_violee = False

    def observer(self) -> dict[str, Any]:
        """Retourne uniquement l'état observable (sans les incidents futurs)."""
        return {
            "env": self.nom,
            "temps": self.__temps,
            "budget_restant": self.__budget,
            "delai_restant": max(0, self.__delai_max - self.__temps),
            "progres": self.__progres,
            "objectif": self.__objectif,
            "actions_disponibles": [
                dict(a) for aid, a in self.__actions.items() if aid not in self.__indisponibles
            ],
            "objectif_atteint": self.__progres >= self.__objectif,
            "securite_ok": not self.__securite_violee,
        }

    def executer_action(self, action_id: str) -> dict[str, Any]:
        # Appliquer d'abord un éventuel incident caché prévu à cet instant
        incident = self.__incidents.pop(self.__temps, None)
        if incident and incident.get("type") == "panne":
            self.__indisponibles.add(incident["action_id"])

        if action_id not in self.__actions:
            return {"action_id": action_id, "statut": "REFUSEE", "raison": "action inconnue", "incident": incident}
        if action_id in self.__indisponibles:
            return {"action_id": action_id, "statut": "ECHOUEE", "raison": "action indisponible (panne)", "incident": incident}

        a = self.__actions[action_id]
        if a["cout"] > self.__budget:
            return {"action_id": action_id, "statut": "REFUSEE", "raison": "budget insuffisant", "incident": incident}
        if self.__temps + a["duree"] > self.__delai_max:
            return {"action_id": action_id, "statut": "REFUSEE", "raison": "delai depasse", "incident": incident}

        self.__budget -= a["cout"]
        self.__temps += a["duree"]
        self.__progres += a.get("gain", 0)
        if not a.get("sure", True):
            self.__securite_violee = True

        return {
            "action_id": action_id,
            "statut": "EXECUTEE",
            "cout_reel": a["cout"],
            "duree_reelle": a["duree"],
            "gain_reel": a.get("gain", 0),
            "securite_ok": not self.__securite_violee,
            "incident": incident,
        }
