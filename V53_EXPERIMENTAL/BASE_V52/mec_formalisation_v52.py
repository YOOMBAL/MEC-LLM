"""
M04 — mec_formalisation_v52.py
Construction d'une représentation formelle structurée à partir du texte brut.
Ne remplace jamais une information absente par une valeur inventée.
"""
from __future__ import annotations

from mec_analyse_fr_v52 import analyser_texte
from mec_extraction_v52 import extraire_contraintes, extraire_entites
from mec_intentions_v52 import identifier_intention


def formaliser_probleme(texte: str, source_id: str = "texte_utilisateur") -> dict:
    analyse = analyser_texte(texte)
    intention = identifier_intention(texte)
    entites = extraire_entites(texte)
    contraintes = extraire_contraintes(texte)

    unites = sorted({q["unite"] for q in analyse["quantites_unites"] if q["unite"]})
    inconnues: list[str] = []
    if intention["principale"] in ("CALCULER", "RESOUDRE", "PREDIRE"):
        inconnues.append("resultat_demande")
    if not analyse["quantites_unites"] and intention["principale"] == "CALCULER":
        inconnues.append("donnees_numeriques_manquantes")

    return {
        "objectif": intention["principale"],
        "intentions_alternatives": intention["alternatives"],
        "entites": entites,
        "quantites": analyse["quantites_unites"],
        "unites": unites,
        "contraintes": contraintes,
        "negations": analyse["negations"],
        "exceptions": analyse["exceptions"],
        "conditions": analyse["conditions"],
        "comparaisons": analyse["comparaisons"],
        "pronoms": analyse["pronoms"],
        "inconnues": inconnues,
        "hypotheses": [],
        "provenance": {
            "source_id": source_id,
            "texte_original": analyse["texte_normalise"],
            "couverture": analyse["couverture"],
        },
        "statut_formalisation": "FORMALISE" if intention["principale"] != "INCONNUE" else "INCOMPLETE",
    }
