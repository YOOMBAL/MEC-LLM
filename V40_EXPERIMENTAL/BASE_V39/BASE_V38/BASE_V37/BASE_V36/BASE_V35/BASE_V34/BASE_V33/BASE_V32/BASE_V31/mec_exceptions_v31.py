"""
mec_exceptions_v31.py — MEC-LLM V31 : Apprentissage des exceptions
===================================================================
Identifie une condition d'exception lorsque une règle générale échoue
uniquement sur un sous-ensemble caractérisé par une propriété booléenne.
"""
from __future__ import annotations

from typing import Any


def detecter_exception(
    observations: list[dict[str, Any]],
    cle_exception: str,
) -> dict[str, Any]:
    """Compare le taux de sortie=True selon cle_exception=False vs True."""
    sans = [o["sortie"] for o in observations if not o["entree"].get(cle_exception, False)]
    avec = [o["sortie"] for o in observations if o["entree"].get(cle_exception, False)]
    if not sans or not avec:
        return {"exception_detectee": False, "statut": "INSUFFISANT"}
    taux_sans = sum(sans) / len(sans)
    taux_avec = sum(avec) / len(avec)
    est_exception = (taux_sans >= 0.8 and taux_avec <= 0.2)
    return {
        "exception_detectee": est_exception,
        "cle_exception": cle_exception,
        "taux_sans": round(taux_sans, 4),
        "taux_avec": round(taux_avec, 4),
        "statut": "EXCEPTION_IDENTIFIEE" if est_exception else "NON_DISCRIMINANT",
    }
