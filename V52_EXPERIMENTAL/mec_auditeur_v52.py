"""
M12 — mec_auditeur_v52.py
Auditeur indépendant de bout en bout et pipeline orchestrateur V52.
"""
from __future__ import annotations

import hashlib
import json

from mec_ambiguite_v52 import classifier_statut_probleme
from mec_construction_probleme_v52 import construire_probleme
from mec_fidelite_v52 import verifier_fidelite
from mec_formalisation_v52 import formaliser_probleme
from mec_reponses_v52 import generer_reponse
from mec_resolution_v52 import resoudre_probleme
from mec_validation_v52 import valider_solution


def sceller_sha256(obj: dict) -> str:
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def auditer_pipeline(texte: str, rep: dict, fidelite: dict, solution: dict, validation: dict, reponse: str) -> dict:
    controles: list[str] = []
    # Contrôle indépendant minimal
    if not texte or not texte.strip():
        controles.append("TEXTE_VIDE")
    if not rep.get("provenance", {}).get("texte_original"):
        controles.append("PROVENANCE_MANQUANTE")
    if solution.get("statut") == "RESOLU" and not validation.get("valide"):
        controles.append("SOLUTION_NON_VALIDEE_TRANSMISE")
    if "RESOLU_ET_VALIDE" in reponse and not validation.get("valide"):
        controles.append("REPONSE_TROMPEUSE")
    if not fidelite.get("fidele") and solution.get("statut") == "RESOLU":
        controles.append("REPRESENTATION_NON_FIDELE_RESOLUE")

    return {
        "audit_ok": len(controles) == 0,
        "anomalies": controles,
        "etape_premiere_erreur": controles[0] if controles else None,
    }


def executer_pipeline_v52(texte: str, source_id: str = "enonce") -> dict:
    rep = formaliser_probleme(texte, source_id=source_id)
    fidelite = verifier_fidelite(texte, rep)
    probleme = construire_probleme(rep, fidelite)
    solution = resoudre_probleme(probleme, texte_original=texte)
    validation = valider_solution(rep, solution)
    statut_prob = classifier_statut_probleme(rep, fidelite, solution)
    reponse = generer_reponse(rep, solution, validation, statut_prob)
    audit = auditer_pipeline(texte, rep, fidelite, solution, validation, reponse)

    paquet = {
        "texte": texte,
        "representation": rep,
        "fidelite": fidelite,
        "probleme": probleme,
        "solution": solution,
        "validation": validation,
        "statut_probleme": statut_prob,
        "reponse": reponse,
        "audit": audit,
    }
    paquet["sceau_sha256"] = sceller_sha256(paquet)
    return paquet
