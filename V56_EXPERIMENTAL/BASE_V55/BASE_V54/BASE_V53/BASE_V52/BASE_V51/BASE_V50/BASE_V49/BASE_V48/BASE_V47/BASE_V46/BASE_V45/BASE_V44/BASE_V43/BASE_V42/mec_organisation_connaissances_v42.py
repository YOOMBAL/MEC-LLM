"""
mec_organisation_connaissances_v42.py — MEC-LLM V42 : Organisation par domaines
================================================================================
Regroupe des concepts en domaines sans imposer de hiérarchie arbitraire.
"""
from __future__ import annotations

from typing import Any


def construire_domaine(nom: str, concepts: list[str], relations: list[dict[str, Any]]) -> dict[str, Any]:
    lies = {r["source"] for r in relations} | {r["cible"] for r in relations}
    isoles = [c for c in concepts if c not in lies]
    return {"domaine": nom, "concepts": list(concepts), "nb_relations": len(relations), "concepts_isoles": isoles}
