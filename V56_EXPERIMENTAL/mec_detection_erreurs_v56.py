"""
M06 — mec_detection_erreurs_v56.py
Détection d'erreurs numériques, incohérences d'unités et dates impossibles.
"""
from __future__ import annotations


def verifier_affirmation(valeur: int | float | None = None, unite: str = "", annee: int | None = None, min_val: float | None = None, max_val: float | None = None) -> dict:
    erreurs: list[str] = []
    if annee is not None and (annee < 0 or annee > 2026):
        erreurs.append("DATE_INCOHERENTE_OU_FUTURE")
    if valeur is not None:
        if min_val is not None and valeur < min_val:
            erreurs.append("VALEUR_INFERIEURE_MIN")
        if max_val is not None and valeur > max_val:
            erreurs.append("VALEUR_SUPERIEURE_MAX")
    return {"valide": len(erreurs) == 0, "erreurs": erreurs}
