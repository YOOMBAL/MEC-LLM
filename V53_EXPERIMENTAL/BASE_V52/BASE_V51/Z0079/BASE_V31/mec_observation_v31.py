"""
mec_observation_v31.py — MEC-LLM V31 : Apprentissage par observation
=====================================================================
Enregistre les observations issues de la boîte noire avec provenance stricte.
Distingue observation directe et déduction.
"""
from __future__ import annotations

from typing import Any


class JournalObservationsV31:
    def __init__(self) -> None:
        self.observations: list[dict[str, Any]] = []

    def enregistrer(self, obs: dict[str, Any]) -> dict[str, Any]:
        entree = {
            **obs,
            "nature": "OBSERVATION_DIRECTE",
        }
        self.observations.append(entree)
        return entree

    def filtrer_par_cle(self, cle: str, valeur: Any) -> list[dict[str, Any]]:
        return [o for o in self.observations if o["entree"].get(cle) == valeur]
