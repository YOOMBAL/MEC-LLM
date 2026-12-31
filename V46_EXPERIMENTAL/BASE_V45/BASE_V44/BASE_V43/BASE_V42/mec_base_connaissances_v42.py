"""
mec_base_connaissances_v42.py — MEC-LLM V42 : Base structurée à 7 niveaux
==========================================================================
Organise les connaissances sans confondre identités, définitions, propriétés,
relations, règles, modèles et domaines, tout en conservant l'historique.
"""
from __future__ import annotations

from typing import Any

NIVEAUX = ("identites", "definitions", "proprietes", "relations", "regles", "modeles", "domaines")


class BaseConnaissancesV42:
    def __init__(self) -> None:
        self.niveaux: dict[str, dict[str, dict[str, Any]]] = {n: {} for n in NIVEAUX}
        self.historique: list[dict[str, Any]] = []

    def ajouter(self, niveau: str, cle: str, contenu: dict[str, Any]) -> None:
        if niveau not in self.niveaux:
            raise ValueError(f"Niveau inconnu : {niveau}")
        if cle in self.niveaux[niveau]:
            self.historique.append({"niveau": niveau, "cle": cle, "ancienne_version": dict(self.niveaux[niveau][cle])})
        self.niveaux[niveau][cle] = dict(contenu)

    def obtenir(self, niveau: str, cle: str) -> dict[str, Any] | None:
        return self.niveaux.get(niveau, {}).get(cle)
