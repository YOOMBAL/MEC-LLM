"""
mec_revision_modele_v32.py — MEC-LLM V32 : Révision du modèle interne
======================================================================
Conserve intégralement l'historique des anciennes règles/prédictions lorsqu'une
observation contredit le modèle.
"""
from __future__ import annotations

from typing import Any


def reviser_regle(
    regle: dict[str, Any],
    observation_contradictoire: dict[str, Any],
    raison: str,
) -> dict[str, Any]:
    historique = list(regle.get("historique", []))
    historique.append({
        "ancienne_regle": {k: v for k, v in regle.items() if k != "historique"},
        "contradiction": observation_contradictoire,
        "raison": raison,
    })
    return {
        **regle,
        "statut": "REVISEE_AVEC_EXCEPTION",
        "exceptions": list(regle.get("exceptions", [])) + [observation_contradictoire],
        "historique": historique,
    }
