"""
mec_modele_environnement_v35.py — MEC-LLM V35 : Modèle interne évolutif
========================================================================
Stocke règles candidates, règles confirmées dans un périmètre, exceptions
et provenance sans jamais promouvoir automatiquement en vérité universelle.
"""
from __future__ import annotations

from typing import Any


class ModeleEnvironnementV35:
    def __init__(self, nom: str) -> None:
        self.nom = nom
        self.regles: dict[str, dict[str, Any]] = {}
        self.exceptions: list[dict[str, Any]] = []
        self.historique_refutees: list[str] = []

    def enregistrer_regle(self, nom: str, statut: str, perimetre: str, provenance: str) -> dict[str, Any]:
        entree = {
            "nom": nom,
            "statut": statut,
            "perimetre": perimetre,
            "provenance": provenance,
            "universelle": False,
        }
        self.regles[nom] = entree
        if statut == "REFUTEE" and nom not in self.historique_refutees:
            self.historique_refutees.append(nom)
        return entree
