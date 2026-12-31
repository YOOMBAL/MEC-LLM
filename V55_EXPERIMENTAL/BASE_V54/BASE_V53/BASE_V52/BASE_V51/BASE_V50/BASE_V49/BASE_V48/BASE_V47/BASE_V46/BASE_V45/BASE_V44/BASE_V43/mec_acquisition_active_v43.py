"""
mec_acquisition_active_v43.py — MEC-LLM V43 : Acquisition active contrôlée
===========================================================================
Interroge un environnement simulé sur une clé ciblée et conserve la provenance.
"""
from __future__ import annotations

from typing import Any


def acquerir_depuis_environnement(env: dict[str, Any], cle: str, question_id: str) -> dict[str, Any]:
    if cle not in env:
        return {"cle": cle, "statut": "NON_TROUVE", "valeur": None, "question_id": question_id}
    return {
        "cle": cle,
        "statut": "ACQUIS_PROVISOIRE",
        "valeur": env[cle],
        "source": f"env:{cle}",
        "question_id": question_id,
    }
