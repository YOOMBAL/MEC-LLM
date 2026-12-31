"""
mec_modelisation_abstraite_v45.py — MEC-LLM V45 : Modèles abstraits
====================================================================
Distingue modèle descriptif, explicatif, prédictif et hypothétique avec historique.
"""
from __future__ import annotations

from typing import Any

TYPES_MODELES = frozenset({"DESCRIPTIF", "EXPLICATIF", "PREDICTIF", "HYPOTHETIQUE"})


class RegistreModelesV45:
    def __init__(self) -> None:
        self.modeles: dict[str, dict[str, Any]] = {}
        self.historique: list[dict[str, Any]] = []

    def enregistrer(self, mid: str, type_m: str, structure: list[str], limites: list[str]) -> None:
        if type_m not in TYPES_MODELES:
            raise ValueError(f"Type inconnu : {type_m}")
        if mid in self.modeles:
            self.historique.append(dict(self.modeles[mid]))
        self.modeles[mid] = {"id": mid, "type": type_m, "structure": list(structure), "limites": list(limites), "statut": "PROVISOIRE"}

    def refuter(self, mid: str, contre_exemple: str) -> None:
        if mid in self.modeles:
            self.historique.append(dict(self.modeles[mid]))
            self.modeles[mid]["statut"] = "REFUTE"
            self.modeles[mid]["contre_exemple"] = contre_exemple
