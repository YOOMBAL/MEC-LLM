"""
mec_observations_v48.py — MEC-LLM V48 : M01 Acquisition, M02 Entités, M03 Propriétés/Relations
================================================================================================
"""
from __future__ import annotations

from typing import Any


def acquerir_observation(oid: str, source: str, instant: int, contenu: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": oid,
        "source": source,
        "instant": instant,
        "contenu": dict(contenu),
        "statut": "OBSERVE",
    }


def fusionner_entites(e1: dict[str, Any], e2: dict[str, Any]) -> dict[str, Any]:
    """Ne fusionne JAMAIS deux entités uniquement sur la base d'un nom identique."""
    if e1.get("id") == e2.get("id"):
        return {"statut": "MEME_ENTITE", "fusion_auto": False}
    if e1.get("nom") == e2.get("nom") and e1.get("proprietes") != e2.get("proprietes"):
        return {"statut": "IDENTITES_DISTINCTES_HOMONYMES", "fusion_auto": False}
    return {"statut": "INCERTAIN", "fusion_auto": False}
