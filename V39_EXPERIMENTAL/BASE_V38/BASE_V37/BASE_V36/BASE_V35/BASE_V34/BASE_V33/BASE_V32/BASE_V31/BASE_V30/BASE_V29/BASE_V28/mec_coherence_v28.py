"""
mec_coherence_v28.py — MEC-LLM V28, Axes D, E, F : Cohérence globale
=====================================================================
Compare des faits issus de passages éloignés et distingue :
  - contradiction_reelle (même sujet, même propriété, même période/contexte)
  - evolution_temporelle (même sujet, même propriété, années différentes)
  - conditionnel_non_contradictoire (un des faits est conditionnel)
  - complementaire (pas d'opposition)
"""
from __future__ import annotations

from typing import Any


def comparer_faits(f1: dict[str, Any], f2: dict[str, Any]) -> dict[str, Any]:
    """Classe la relation de cohérence entre deux faits structurés."""
    meme_cible = (f1["sujet"] == f2["sujet"] and f1["propriete"] == f2["propriete"])
    if not meme_cible:
        return {"type": "complementaire", "passages": [f1["phrase_id"], f2["phrase_id"]]}

    opposition = (f1["negation"] != f2["negation"])
    if not opposition:
        return {"type": "complementaire", "passages": [f1["phrase_id"], f2["phrase_id"]]}

    # Conditionnel ne crée pas de contradiction avec un fait affirmé
    if f1.get("statut_epistemique") == "CONDITIONNEL" or f2.get("statut_epistemique") == "CONDITIONNEL":
        return {
            "type": "conditionnel_non_contradictoire",
            "passages": [f1["phrase_id"], f2["phrase_id"]],
            "justification": "l'un des passages exprime une condition, pas un fait affirme",
        }

    # Évolution temporelle : années distinctes
    a1, a2 = f1.get("annee"), f2.get("annee")
    if a1 is not None and a2 is not None and a1 != a2:
        return {
            "type": "evolution_temporelle",
            "passages": [f1["phrase_id"], f2["phrase_id"]],
            "annees": [a1, a2],
            "justification": f"changement d'etat entre {a1} et {a2}",
        }

    # Contradiction réelle
    return {
        "type": "contradiction_reelle",
        "passages": [f1["phrase_id"], f2["phrase_id"]],
        "justification": f"opposition directe sur ({f1['sujet']}, {f1['propriete']})",
    }
