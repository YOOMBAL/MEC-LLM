"""
M06 — mec_construction_probleme_v52.py
Transforme une représentation formelle vérifiée en problème exploitable.
"""
from __future__ import annotations


def construire_probleme(rep: dict, fidelite: dict) -> dict:
    if not fidelite.get("fidele", False):
        return {
            "exploitable": False,
            "raison": "REPRESENTATION_NON_FIDELE",
            "anomalies": fidelite.get("anomalies", []),
            "objectif": rep.get("objectif", "INCONNUE"),
            "donnees_fournies": rep.get("quantites", []),
            "contraintes": rep.get("contraintes", []),
            "regles_selectionnees": [],
        }

    regles: list[str] = []
    obj = rep.get("objectif", "INCONNUE")
    if obj == "CALCULER":
        regles.append("ARITHMETIQUE_DE_BASE")
    elif obj == "VERIFIER":
        regles.append("VERIFICATION_CONTRAINTES")
    elif obj == "CONTRADICTION":
        regles.append("DETECTION_CONTRADICTION")
    elif obj == "PLANIFIER":
        regles.append("ORDONNANCEMENT_DEPENDANCES")
    elif obj == "COMPARER":
        regles.append("COMPARAISON_GRANDEURS")
    elif obj == "PREDIRE":
        regles.append("INDUCTION_SUITE_V50")
    else:
        regles.append("ABSTENTION_OU_CLARIFICATION")

    if rep.get("contraintes"):
        regles.append("FILTRE_CONTRAINTES")

    return {
        "exploitable": obj != "INCONNUE",
        "raison": "OK" if obj != "INCONNUE" else "INTENTION_INCONNUE",
        "objectif": obj,
        "donnees_fournies": rep.get("quantites", []),
        "unites": rep.get("unites", []),
        "contraintes": rep.get("contraintes", []),
        "negations": rep.get("negations", []),
        "exceptions": rep.get("exceptions", []),
        "inconnues": rep.get("inconnues", []),
        "regles_selectionnees": regles,
    }
