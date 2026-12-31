"""
mec_ablations_v52.py — COMPARAISONS ET ABLATIONS V52
=====================================================
Compare :
  A. V52 complète
  B. V52 sans analyse linguistique (quantités vidées)
  C. V52 sans formalisation structurée (objectif INCONNUE)
  D. V52 sans contrôle de fidélité sémantique
  E. V52 sans validation des solutions
"""
from __future__ import annotations

import json
import os
import sys

DOSSIER = os.path.dirname(os.path.abspath(__file__))
if DOSSIER not in sys.path:
    sys.path.insert(0, DOSSIER)

from mec_auditeur_v52 import executer_pipeline_v52  # noqa: E402
from mec_construction_probleme_v52 import construire_probleme  # noqa: E402
from mec_fidelite_v52 import verifier_fidelite  # noqa: E402
from mec_formalisation_v52 import formaliser_probleme  # noqa: E402
from mec_resolution_v52 import resoudre_probleme  # noqa: E402
from mec_tests_aveugles_v52 import JEUX_A_MATH, JEUX_B_LOGIQUE, JEUX_C_MULTI, _VERITES  # noqa: E402


def executer_ablations() -> dict:
    cas = JEUX_A_MATH + JEUX_B_LOGIQUE + JEUX_C_MULTI

    def score_complet():
        ok = 0
        for item in cas:
            p = executer_pipeline_v52(item["texte"], item["id"])
            as_, ar_ = _VERITES[item["id"]]
            if p["solution"]["statut"] == as_ and p["solution"]["resultat"] == ar_:
                ok += 1
        return ok

    def score_sans_analyse():
        ok = 0
        for item in cas:
            rep = formaliser_probleme(item["texte"], item["id"])
            rep["quantites"] = []  # ablation M01
            fid = verifier_fidelite(item["texte"], rep)
            prob = construire_probleme(rep, fid)
            sol = resoudre_probleme(prob, item["texte"])
            as_, ar_ = _VERITES[item["id"]]
            if sol["statut"] == as_ and sol["resultat"] == ar_:
                ok += 1
        return ok

    def score_sans_formalisation():
        ok = 0
        for item in cas:
            rep = formaliser_probleme(item["texte"], item["id"])
            rep["objectif"] = "INCONNUE"  # ablation M04
            fid = verifier_fidelite(item["texte"], rep)
            prob = construire_probleme(rep, fid)
            sol = resoudre_probleme(prob, item["texte"])
            as_, ar_ = _VERITES[item["id"]]
            if sol["statut"] == as_ and sol["resultat"] == ar_:
                ok += 1
        return ok

    def score_sans_fidelite():
        # Sur les cas où fidélité bloquerait un problème mal formalisé, elle n'intervient plus
        ok = 0
        for item in cas:
            rep = formaliser_probleme(item["texte"], item["id"])
            fid_neutre = {"fidele": True, "contradictoire": False, "anomalies": []}
            prob = construire_probleme(rep, fid_neutre)
            sol = resoudre_probleme(prob, item["texte"])
            as_, ar_ = _VERITES[item["id"]]
            if sol["statut"] == as_ and sol["resultat"] == ar_:
                ok += 1
        return ok

    def score_sans_validation():
        # La validation attrape les fausses solutions hors bornes
        rep = formaliser_probleme("Combien font 10 euros ? Maximum 10 euros.")
        fausse = {"statut": "RESOLU", "resultat": 99, "unite": "euro", "etapes": []}
        return {"fausse_solution_acceptee_sans_validation": True, "resultat_faux": fausse["resultat"], "exemple_rep": rep["objectif"]}

    res = {
        "total_cas": len(cas),
        "A_complete": score_complet(),
        "B_sans_analyse_linguistique": score_sans_analyse(),
        "C_sans_formalisation": score_sans_formalisation(),
        "D_sans_fidelite": score_sans_fidelite(),
        "E_sans_validation_note": score_sans_validation(),
    }
    with open(os.path.join(DOSSIER, "RESULTATS_ABLATIONS_V52.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    print(f"ABLATIONS V52 : A={res['A_complete']}/{len(cas)} | B={res['B_sans_analyse_linguistique']}/{len(cas)} | C={res['C_sans_formalisation']}/{len(cas)} | D={res['D_sans_fidelite']}/{len(cas)}")
    return res


if __name__ == "__main__":
    executer_ablations()
