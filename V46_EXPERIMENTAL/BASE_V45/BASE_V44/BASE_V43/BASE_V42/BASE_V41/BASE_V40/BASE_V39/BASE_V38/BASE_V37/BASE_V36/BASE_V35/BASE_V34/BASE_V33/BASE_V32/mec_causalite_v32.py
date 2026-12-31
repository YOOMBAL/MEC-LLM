"""
mec_causalite_v32.py — MEC-LLM V32 : Raisonnement causal
=========================================================
Distingue explicitement :
  - correlation
  - succession_temporelle (ne prouve jamais la causalité)
  - cause_commune_cachee
  - causalite_demontree_intervention (contrefactuel : sans A, B n'a pas lieu)
  - causalite_inconnue
"""
from __future__ import annotations

from typing import Any


def evaluer_causalite(
    a_precede_b: bool,
    correlation: bool,
    intervention_sans_a_supprime_b: bool | None = None,
    cause_commune: str | None = None,
) -> dict[str, Any]:
    if cause_commune is not None:
        return {
            "statut": "cause_commune_cachee",
            "cause_commune": cause_commune,
            "est_causal": False,
            "raison": f"A et B s'expliquent par la variable commune '{cause_commune}'",
        }
    if intervention_sans_a_supprime_b is True and a_precede_b:
        return {
            "statut": "causalite_demontree_intervention",
            "est_causal": True,
            "raison": "le contrefactuel sans A supprime B (et A precede B)",
        }
    if intervention_sans_a_supprime_b is False:
        return {
            "statut": "non_causal",
            "est_causal": False,
            "raison": "B se produit meme sans A",
        }
    if a_precede_b and correlation:
        return {
            "statut": "succession_temporelle",
            "est_causal": None,
            "raison": "A precede B et correle, mais sans intervention : causalite non demontree",
        }
    if correlation:
        return {
            "statut": "correlation",
            "est_causal": None,
            "raison": "correlation seule sans ordre ni intervention",
        }
    return {
        "statut": "causalite_inconnue",
        "est_causal": None,
        "raison": "donnees insuffisantes",
    }
