"""
mec_decomposition_v33.py — MEC-LLM V33 : Décomposition et ordonnancement
=========================================================================
Trie les tâches selon leurs dépendances (tri topologique), détecte les cycles
et identifie les tâches exécutables en parallèle (niveaux).
"""
from __future__ import annotations

from typing import Any


def decomposer_taches(taches: list[dict[str, Any]]) -> dict[str, Any]:
    """
    Chaque tâche : {'id': str, 'dependances': [ids], 'duree': int, 'cout': int}.
    Retourne {'statut': 'OK'|'CYCLE', 'ordre': [...], 'niveaux_paralleles': [[...]]}.
    """
    par_id = {t["id"]: t for t in taches}
    faits: set[str] = set()
    niveaux: list[list[str]] = []
    ordre: list[str] = []
    restants = set(par_id.keys())

    while restants:
        prets = sorted(
            tid for tid in restants
            if all(d in faits for d in par_id[tid].get("dependances", []))
        )
        if not prets:
            return {
                "statut": "CYCLE_OU_DEPENDANCE_MANQUANTE",
                "ordre": ordre,
                "niveaux_paralleles": niveaux,
                "bloques": sorted(restants),
            }
        niveaux.append(prets)
        ordre.extend(prets)
        faits.update(prets)
        restants -= set(prets)

    return {
        "statut": "OK",
        "ordre": ordre,
        "niveaux_paralleles": niveaux,
        "bloques": [],
    }
