"""
M09 — mec_lacunes_v55.py
Détection des informations manquantes et génération de questions de clarification.
"""
from __future__ import annotations


def detecter_lacunes(cles_requises: list[str], connaissances: list[dict]) -> dict:
    presentes = {k.get("cle") for k in connaissances if k.get("statut_validation") == "FAIT_VALIDE"}
    manquantes = [c for c in cles_requises if c not in presentes]
    questions = [f"Quelle est la valeur sourcée pour '{c}' ?" for c in manquantes]
    return {"manquantes": manquantes, "questions": questions, "complet": len(manquantes) == 0}
