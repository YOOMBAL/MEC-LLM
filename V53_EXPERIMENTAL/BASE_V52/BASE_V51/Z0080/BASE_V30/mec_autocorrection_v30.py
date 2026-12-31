"""
mec_autocorrection_v30.py — MEC-LLM V30 : Auto-correction contrôlée
====================================================================
Identifie une erreur après révélation de la vérité, enregistre le contre-exemple
et restreint la règle (sans jamais modifier la vérité attendue).
"""
from __future__ import annotations

from typing import Any


def corriger_regle(
    regle: dict[str, Any],
    contre_exemple_sujet: str,
    nouvelle_precision: float | None = None,
) -> dict[str, Any]:
    """Ajoute un contre-exemple à une règle et restreint son statut."""
    nouveaux_ce = list(regle["contre_exemples"])
    if contre_exemple_sujet not in nouveaux_ce:
        nouveaux_ce.append(contre_exemple_sujet)
    nb_pos = len(regle["positifs"])
    nb_tot = nb_pos + len(nouveaux_ce)
    prec = nouvelle_precision if nouvelle_precision is not None else (nb_pos / nb_tot if nb_tot else 0.0)
    return {
        **regle,
        "contre_exemples": nouveaux_ce,
        "support": nb_tot,
        "precision": round(prec, 4),
        "statut": "REGLE_CANDIDATE",
        "universelle": False,
        "correction_appliquee": f"ajout du contre-exemple '{contre_exemple_sujet}'",
    }
