"""
M10 — mec_apprentissage_erreurs_v52.py
Journalisation structurée des erreurs et vérification de non-régression d'une correction.
"""
from __future__ import annotations


class RegistreErreursV52:
    def __init__(self) -> None:
        self.erreurs: list[dict] = []

    def enregistrer(self, id_cas: str, etape: str, description: str, hypothese_correction: str) -> dict:
        entree = {
            "id_cas": id_cas,
            "etape": etape,
            "description": description,
            "hypothese_correction": hypothese_correction,
            "statut": "ENREGISTREE",
        }
        self.erreurs.append(entree)
        return entree

    def verifier_correction(self, id_cas: str, avant_ok: int, apres_ok: int, total: int, cas_corrige_ok: bool) -> dict:
        sans_regression = apres_ok >= avant_ok and cas_corrige_ok
        for e in self.erreurs:
            if e["id_cas"] == id_cas:
                e["statut"] = "VALIDEE_SANS_REGRESSION" if sans_regression else "REJETEE_REGRESSION"
        return {
            "id_cas": id_cas,
            "avant_ok": avant_ok,
            "apres_ok": apres_ok,
            "total": total,
            "cas_corrige_ok": cas_corrige_ok,
            "sans_regression": sans_regression,
        }
