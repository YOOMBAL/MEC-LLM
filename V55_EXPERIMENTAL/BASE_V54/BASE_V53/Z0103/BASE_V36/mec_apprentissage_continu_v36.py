"""
mec_apprentissage_continu_v36.py — MEC-LLM V36 : Apprentissage incrémental
=========================================================================
Intègre de nouveaux épisodes sans effacer les acquis antérieurs.
Mesure le taux de conservation (anti-oubli catastrophique).
"""
from __future__ import annotations

from typing import Any

from mec_memoire_cumulative_v36 import MemoireCumulativeV36


def executer_episode(
    memoire: MemoireCumulativeV36,
    episode_id: str,
    elements: list[dict[str, Any]],
) -> dict[str, Any]:
    ids_avant = set(memoire.connaissances.keys())
    ajoutes = []
    for e in elements:
        k = memoire.ajouter(
            sujet=e["sujet"],
            relation=e["relation"],
            objet=e["objet"],
            statut=e.get("statut", "OBSERVATION"),
            provenance=f"{episode_id}:{e.get('provenance', 'obs')}",
            dependances=e.get("dependances"),
            perimetre=e.get("perimetre", episode_id),
        )
        ajoutes.append(k["id"])
    ids_apres = set(memoire.connaissances.keys())
    conserves = len(ids_avant & ids_apres)
    taux_conservation = conserves / len(ids_avant) if ids_avant else 1.0
    return {
        "episode": episode_id,
        "ids_avant": len(ids_avant),
        "ids_apres": len(ids_apres),
        "conserves": conserves,
        "taux_conservation": round(taux_conservation, 4),
    }
