"""
mec_etat_monde_v48.py — MEC-LLM V48 : M05 État du monde & M06 Mémoire temporelle
=================================================================================
Conserve l'historique daté de chaque propriété sans jamais écraser les anciennes valeurs.
"""
from __future__ import annotations

from typing import Any


class EtatMondeV48:
    def __init__(self) -> None:
        self.entites: dict[str, dict[str, Any]] = {}
        self.historique: list[dict[str, Any]] = []

    def observer_propriete(self, entite: str, cle: str, valeur: Any, instant: int, source: str) -> None:
        e = self.entites.setdefault(entite, {})
        if cle in e:
            self.historique.append({
                "entite": entite, "cle": cle,
                "ancienne_valeur": e[cle]["valeur"],
                "ancien_instant": e[cle]["instant"],
                "statut": "OBSOLETE",
            })
        e[cle] = {"valeur": valeur, "instant": instant, "source": source, "statut": "OBSERVE"}

    def valeur_actuelle(self, entite: str, cle: str) -> Any:
        return self.entites.get(entite, {}).get(cle, {}).get("valeur")
