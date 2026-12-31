"""
mec_memoire_apprentissage_v31.py — MEC-LLM V31 : Mémoire d'apprentissage
=========================================================================
Conserve les expériences, erreurs et décisions sans jamais promouvoir
automatiquement une règle au rang de vérité universelle.
"""
from __future__ import annotations

from typing import Any


class MemoireApprentissageV31:
    def __init__(self) -> None:
        self.experiences: list[dict[str, Any]] = []
        self.regles: list[dict[str, Any]] = []

    def enregistrer_experience(self, exp: dict[str, Any]) -> None:
        self.experiences.append(dict(exp))

    def enregistrer_regle(self, nom: str, statut: str, perimetre: str) -> dict[str, Any]:
        regle = {
            "nom": nom,
            "statut": statut,
            "perimetre": perimetre,
            "universelle": False,
        }
        self.regles.append(regle)
        return regle
