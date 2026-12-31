"""
mec_apprentissage_multidomaine_v43.py — MEC-LLM V43 : Apprentissage multidomaine
=================================================================================
Maintient des environnements isolés par domaine sans transfert automatique.
"""
from __future__ import annotations

from typing import Any

DOMAINES = (
    "mathematiques", "francais", "physique", "electricite", "biologie",
    "informatique", "geographie", "economie", "mecanique", "logique",
)


class MemoireMultidomaineV43:
    def __init__(self) -> None:
        self.espaces: dict[str, dict[str, Any]] = {d: {} for d in DOMAINES}

    def ajouter(self, domaine: str, cle: str, valeur: Any) -> None:
        if domaine not in self.espaces:
            raise ValueError(f"Domaine inconnu : {domaine}")
        self.espaces[domaine][cle] = valeur

    def lire(self, domaine: str, cle: str) -> Any:
        return self.espaces.get(domaine, {}).get(cle)
