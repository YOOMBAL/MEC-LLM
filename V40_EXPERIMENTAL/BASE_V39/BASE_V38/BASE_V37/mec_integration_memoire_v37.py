"""
mec_integration_memoire_v37.py — MEC-LLM V37 : Intégration mémoire V36
=======================================================================
Relie les concepts V37 à la MemoireCumulativeV36 en préservant la provenance.
"""
from __future__ import annotations

import os
import sys
from typing import Any

DOSSIER = os.path.dirname(os.path.abspath(__file__))
BASE_V36 = os.path.join(DOSSIER, "BASE_V36")
if BASE_V36 not in sys.path:
    sys.path.insert(0, BASE_V36)

from mec_memoire_cumulative_v36 import MemoireCumulativeV36  # noqa: E402


def integrer_concept_en_memoire(mem: MemoireCumulativeV36, concept: dict[str, Any]) -> list[str]:
    ids: list[str] = []
    k = mem.ajouter(concept["identite"], "categorie", concept["categorie"],
                    concept["statut"], concept["sources"][0])
    ids.append(k["id"])
    for prop, val in concept.get("proprietes", {}).items():
        kp = mem.ajouter(concept["identite"], prop, val, concept["statut"], concept["sources"][0])
        ids.append(kp["id"])
    return ids
