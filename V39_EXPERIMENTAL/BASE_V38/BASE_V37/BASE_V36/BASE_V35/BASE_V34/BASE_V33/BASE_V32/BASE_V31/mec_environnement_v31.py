"""
mec_environnement_v31.py — MEC-LLM V31 : Environnements inconnus (boîte noire)
================================================================================
Les règles cachées sont encapsulées dans une fonction privée `_regle` ;
le moteur ne peut interagir qu'en appelant `observer(entree)`.
"""
from __future__ import annotations

from typing import Any, Callable


class EnvironnementBoiteNoireV31:
    def __init__(self, nom: str, regle_cachee: Callable[[dict[str, Any]], bool]) -> None:
        self.nom = nom
        self.__regle_cachee = regle_cachee
        self._compteur_appels = 0

    def observer(self, entree: dict[str, Any]) -> dict[str, Any]:
        """Exécute la boîte noire et retourne uniquement le résultat observable."""
        self._compteur_appels += 1
        resultat = bool(self.__regle_cachee(entree))
        return {
            "env": self.nom,
            "appel_id": f"OBS_{self._compteur_appels:04d}",
            "entree": dict(entree),
            "sortie": resultat,
        }

    def nb_appels(self) -> int:
        return self._compteur_appels


def creer_env_simple() -> EnvironnementBoiteNoireV31:
    # Règle cachée : flottant si materiau == 'bois'
    return EnvironnementBoiteNoireV31("ENV_SIMPLE", lambda e: e.get("materiau") == "bois")


def creer_env_exception() -> EnvironnementBoiteNoireV31:
    # Règle cachée : vole si classe == 'oiseau' SAUF si poids_lourd == True
    return EnvironnementBoiteNoireV31(
        "ENV_EXCEPTION",
        lambda e: e.get("classe") == "oiseau" and not e.get("poids_lourd", False),
    )


def creer_env_conditionnel() -> EnvironnementBoiteNoireV31:
    # Règle cachée : conducteur si metal == True ET sec == False (humide)
    return EnvironnementBoiteNoireV31(
        "ENV_CONDITIONNEL",
        lambda e: bool(e.get("metal", False)) and not bool(e.get("sec", True)),
    )


def creer_env_transfert_incompatible() -> EnvironnementBoiteNoireV31:
    # Règle cachée inverse : flottant si materiau == 'liege' (pas 'bois')
    return EnvironnementBoiteNoireV31("ENV_INCOMPATIBLE", lambda e: e.get("materiau") == "liege")
