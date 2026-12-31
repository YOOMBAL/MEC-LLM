"""
mec_mission_v47.py — MEC-LLM V47 : M01 Formalisation, M02 Décomposition, M03 Planification
===========================================================================================
"""
from __future__ import annotations

from typing import Any


def formaliser_mission(objectif: str, contraintes_obligatoires: list[str], ressources: dict[str, int],
                       requis: list[str], disponibles: dict[str, Any]) -> dict[str, Any]:
    manquantes = [r for r in requis if r not in disponibles]
    return {
        "objectif": objectif,
        "contraintes_obligatoires": list(contraintes_obligatoires),
        "ressources": dict(ressources),
        "informations_manquantes": manquantes,
        "statut": "INCOMPLETE" if manquantes else "FORMALISEE",
    }


def decomposer_objectifs(sous_objectifs: dict[str, list[str]]) -> dict[str, Any]:
    ordre: list[str] = []
    visites: set[str] = set()
    pile: set[str] = set()

    def dfs(n: str) -> bool:
        if n in pile:
            return False
        if n in visites:
            return True
        pile.add(n)
        for dep in sous_objectifs.get(n, []):
            if not dfs(dep):
                return False
        pile.remove(n)
        visites.add(n)
        ordre.append(n)
        return True

    for s in sous_objectifs:
        if not dfs(s):
            return {"statut": "CYCLE_DETECTE", "ordre": []}
    return {"statut": "DECOMPOSEE", "ordre": ordre}


def planifier_mission(taches: list[dict[str, Any]], budget_ressource: int) -> dict[str, Any]:
    cout_total = sum(int(t.get("cout", 1)) for t in taches)
    if cout_total > budget_ressource:
        return {"statut": "IMPOSSIBLE_RESSOURCES", "cout_total": cout_total, "budget": budget_ressource, "plan": []}
    return {"statut": "PLANIFIEE", "cout_total": cout_total, "budget": budget_ressource, "plan": list(taches)}
