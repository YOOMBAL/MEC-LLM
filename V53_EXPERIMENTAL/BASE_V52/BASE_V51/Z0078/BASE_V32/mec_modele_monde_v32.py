"""
mec_modele_monde_v32.py — MEC-LLM V32 : Modèle interne du monde
================================================================
Représente un état du monde à un instant t (entités, propriétés, relations,
visibilité, provenance) et permet de créer des copies isolées (pour simulation).
"""
from __future__ import annotations

import copy
from typing import Any


class ModeleMondeV32:
    def __init__(self, instant: int = 0) -> None:
        self.instant = instant
        self.entites: dict[str, dict[str, Any]] = {}

    def definir_entite(
        self,
        eid: str,
        proprietes: dict[str, Any],
        provenance: str,
        visible: bool = True,
    ) -> None:
        self.entites[eid] = {
            "id": eid,
            "proprietes": dict(proprietes),
            "visible": visible,
            "provenance": provenance,
            "instant_maj": self.instant,
        }

    def copier(self) -> "ModeleMondeV32":
        return copy.deepcopy(self)

    def etat_snapshot(self) -> dict[str, Any]:
        return {"instant": self.instant, "entites": copy.deepcopy(self.entites)}
