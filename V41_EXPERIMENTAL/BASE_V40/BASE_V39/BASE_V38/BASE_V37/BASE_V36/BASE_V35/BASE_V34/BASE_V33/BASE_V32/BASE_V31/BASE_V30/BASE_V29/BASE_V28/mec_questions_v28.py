"""
mec_questions_v28.py — MEC-LLM V28, Axe G : Questions multi-passages
=====================================================================
Répond à des questions sur des faits extraits de plusieurs paragraphes
en retournant obligatoirement :
  resultat, statut (ECRIT, DEDUIT, CONTREDIT, INCONNU, AMBIGU),
  passages (IDs sources), regle, justification.
"""
from __future__ import annotations

from typing import Any

from mec_coherence_v28 import comparer_faits


def repondre_multi_passages(
    faits: list[dict[str, Any]],
    sujet: str,
    propriete: str,
    annee: int | None = None,
) -> dict[str, Any]:
    """Interroge les faits extraits d'un texte multi-paragraphes."""
    correspondants = [
        f for f in faits
        if f["sujet"] == sujet and f["propriete"] == propriete
        and (annee is None or f.get("annee") == annee)
    ]

    if not correspondants:
        return {
            "question": f"{sujet} possede-t-il {propriete}" + (f" en {annee}" if annee else "") + " ?",
            "resultat": None,
            "statut": "INCONNU",
            "passages": [],
            "regle": "AUCUNE",
            "justification": "aucun passage pertinent trouve",
        }

    # Vérifier d'abord les faits conditionnels isolés
    affirmatifs = [f for f in correspondants if f.get("statut_epistemique") != "CONDITIONNEL"]
    if not affirmatifs:
        return {
            "question": f"{sujet} possede-t-il {propriete} ?",
            "resultat": None,
            "statut": "INCONNU",
            "passages": [f["phrase_id"] for f in correspondants],
            "regle": "CONDITIONNEL_NON_ACQUIS",
            "justification": "seule une affirmation conditionnelle existe (non promue en fait acquis)",
        }

    # Détecter contradictions réelles vs évolutions temporelles
    for i in range(len(affirmatifs)):
        for j in range(i + 1, len(affirmatifs)):
            comp = comparer_faits(affirmatifs[i], affirmatifs[j])
            if comp["type"] == "contradiction_reelle":
                return {
                    "question": f"{sujet} possede-t-il {propriete} ?",
                    "resultat": None,
                    "statut": "CONTREDIT",
                    "passages": comp["passages"],
                    "regle": "COHERENCE_INTER_PARAGRAPHES",
                    "justification": comp["justification"],
                }

    # Réponse basée sur le passage pertinent le plus récent si année non précisée
    cible = max(affirmatifs, key=lambda x: x.get("annee") or 0)
    return {
        "question": f"{sujet} possede-t-il {propriete}" + (f" en {annee}" if annee else "") + " ?",
        "resultat": not cible["negation"],
        "statut": "ECRIT" if len(affirmatifs) == 1 else "DEDUIT",
        "passages": [cible["phrase_id"]],
        "regle": "EXTRACTION_PASSAGE_SOURCE" if len(affirmatifs) == 1 else "SELECTION_TEMPORELLE_RECENTE",
        "justification": f"issu du passage {cible['phrase_id']}"
        + (f" (annee {cible['annee']})" if cible.get("annee") else ""),
    }
