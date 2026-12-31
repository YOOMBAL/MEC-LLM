"""
M11 — mec_reponses_v52.py
Génération de réponses structurées en français naturel, proportionnées aux preuves.
"""
from __future__ import annotations


def generer_reponse(rep: dict, solution: dict, validation: dict, statut_prob: dict) -> str:
    classe = statut_prob.get("classe", "CLAIR")
    obj = rep.get("objectif", "INCONNUE")

    if classe in ("CONTRADICTOIRE", "AMBIGU", "INCOMPLET", "SOUS_DETERMINE"):
        return (
            f"Statut : {classe}. Objectif identifié : {obj}. "
            f"Raison : {statut_prob.get('message', '')} "
            f"Aucune conclusion définitive n'est formulée sans précision supplémentaire."
        )

    if not validation.get("valide", False):
        return (
            f"Statut : SOLUTION_REJETEE. Objectif : {obj}. "
            f"Erreurs détectées : {validation.get('erreurs', [])}."
        )

    res = solution.get("resultat")
    unite = solution.get("unite", "")
    texte_res = f"{res} {unite}".strip() if unite else str(res)
    return (
        f"Statut : RESOLU_ET_VALIDE. Objectif : {obj}. "
        f"Conclusion : {texte_res}. "
        f"Étapes : {' ; '.join(solution.get('etapes', []))}."
    )
