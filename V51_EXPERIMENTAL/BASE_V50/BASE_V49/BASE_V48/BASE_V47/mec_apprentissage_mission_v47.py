"""
mec_apprentissage_mission_v47.py — MEC-LLM V47 : M09 Apprentissage par expérience
==================================================================================
"""
from __future__ import annotations

from typing import Any


def enregistrer_lecon(journal: list[dict[str, Any]], mission_id: str, type_erreur: str, correction: str) -> dict[str, Any]:
    entree = {"mission_id": mission_id, "type_erreur": type_erreur, "correction": correction, "statut": "PROVISOIRE"}
    journal.append(entree)
    return entree
