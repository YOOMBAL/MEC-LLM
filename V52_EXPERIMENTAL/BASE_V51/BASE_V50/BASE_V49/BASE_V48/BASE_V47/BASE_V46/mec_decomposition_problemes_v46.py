"""
mec_decomposition_problemes_v46.py — MEC-LLM V46 : Décomposition & dépendances
===============================================================================
Ordonne des sous-tâches par tri topologique et détecte les cycles.
"""
from __future__ import annotations

from typing import Any


def decomposer_et_ordonner(taches: dict[str, list[str]]) -> dict[str, Any]:
    ordre: list[str] = []
    visites: set[str] = set()
    en_cours: set[str] = set()

    def dfs(n: str) -> bool:
        if n in en_cours:
            return False
        if n in visites:
            return True
        en_cours.add(n)
        for dep in taches.get(n, []):
            if not dfs(dep):
                return False
        en_cours.remove(n)
        visites.add(n)
        ordre.append(n)
        return True

    for t in taches:
        if not dfs(t):
            return {"statut": "CYCLE_DETECTE", "ordre": []}
    return {"statut": "ORDONNE", "ordre": ordre}
