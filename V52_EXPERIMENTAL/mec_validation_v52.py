"""
M08 — mec_validation_v52.py
Validation indépendante d'une solution vis-à-vis de la représentation et des contraintes.
"""
from __future__ import annotations


def valider_solution(rep: dict, solution: dict) -> dict:
    erreurs: list[str] = []
    statut = solution.get("statut")

    if statut != "RESOLU":
        return {
            "valide": statut in ("CONTRADICTOIRE", "SOUS_DETERMINE", "AMBIGU_UNITES"),
            "type_validation": "ABSTENTION_OU_REFUS" if statut in ("CONTRADICTOIRE", "SOUS_DETERMINE", "AMBIGU_UNITES") else "ECHEC",
            "erreurs": [],
        }

    res = solution.get("resultat")
    # 1. Cohérence d'unité pour CALCULER
    if rep.get("objectif") == "CALCULER":
        if not isinstance(res, (int, float)):
            erreurs.append("Résultat numérique attendu pour CALCULER.")
        u_sol = solution.get("unite", "")
        if u_sol and u_sol not in rep.get("unites", []):
            erreurs.append(f"Unité de solution '{u_sol}' absente des unités de l'énoncé.")
        # 2. Respect des bornes MIN/MAX si présentes
        for c in rep.get("contraintes", []):
            if not isinstance(c.get("valeur"), (int, float)) or not isinstance(res, (int, float)):
                continue
            if c.get("unite") and u_sol and c["unite"] != u_sol:
                continue
            if c["type"] == "MIN" and res < c["valeur"]:
                erreurs.append(f"Résultat {res} < contrainte MIN {c['valeur']}.")
            if c["type"] == "MAX" and res > c["valeur"]:
                erreurs.append(f"Résultat {res} > contrainte MAX {c['valeur']}.")

    return {
        "valide": len(erreurs) == 0,
        "type_validation": "SOLUTION_VALIDEE" if not erreurs else "SOLUTION_REJETEE",
        "erreurs": erreurs,
    }
