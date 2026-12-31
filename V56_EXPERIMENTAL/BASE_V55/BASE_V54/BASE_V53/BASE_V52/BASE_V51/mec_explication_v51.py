"""
mec_explication_v51.py — MEC-LLM V51 : M11 Explication structurée FR
=====================================================================
"""
from __future__ import annotations

from typing import Any


def expliquer(objectif: str, faits: list[str], conclusion: str, limites: str) -> str:
    return (
        f"Objectif : {objectif}\n"
        f"Faits mobilisés : {', '.join(faits)}\n"
        f"Conclusion : {conclusion}\n"
        f"Limites : {limites}"
    )
