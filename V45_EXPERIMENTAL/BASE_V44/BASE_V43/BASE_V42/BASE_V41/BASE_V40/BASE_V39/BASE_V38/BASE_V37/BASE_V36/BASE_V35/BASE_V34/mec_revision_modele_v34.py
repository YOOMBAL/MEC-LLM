"""
mec_revision_modele_v34.py — MEC-LLM V34 : Révision du modèle
==============================================================
Enregistre une révision à la suite d'un écart prévision/résultat sans jamais
promouvoir automatiquement une règle au statut VALIDEE.
"""
from __future__ import annotations

from typing import Any


def proposer_revision(ecart: dict[str, Any], action_id: str | None) -> dict[str, Any]:
    if ecart["conforme"]:
        return {"revision_requise": False, "statut": "AUCUNE"}
    return {
        "revision_requise": True,
        "action_concernee": action_id,
        "statut": "A_VERIFIER",
        "cause": ecart["type_ecart"],
        "detail": ecart["detail"],
        "promue_validee_auto": False,
    }
