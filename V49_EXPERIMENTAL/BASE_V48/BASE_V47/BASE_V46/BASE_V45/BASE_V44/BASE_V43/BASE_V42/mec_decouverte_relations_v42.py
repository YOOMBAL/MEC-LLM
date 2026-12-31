"""
mec_decouverte_relations_v42.py — MEC-LLM V42 : Découverte & validation de relations
=====================================================================================
Toute relation candidate démarre en statut PROVISOIRE et exige une preuve pour être validée.
"""
from __future__ import annotations

from typing import Any


def proposer_relation(source: str, rel: str, cible: str, provenance: str, preuve: str | None = None) -> dict[str, Any]:
    statut = "VALIDE" if preuve else "PROVISOIRE"
    return {
        "source": source, "rel": rel, "cible": cible,
        "provenance": provenance, "preuve": preuve,
        "statut": statut,
    }
