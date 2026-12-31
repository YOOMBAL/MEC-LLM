"""
mec_transfert_v35.py — MEC-LLM V35 : Transfert vers un nouvel environnement
============================================================================
Vérifie empiriquement si une règle découverte s'applique à un nouvel
environnement avant tout transfert.
"""
from __future__ import annotations

from typing import Any, Callable


def verifier_transfert(
    regle_nom: str,
    regle_fn: Callable[[dict[str, Any]], bool],
    oracle_cible: Callable[[dict[str, Any]], bool],
    echantillon: list[dict[str, Any]],
) -> dict[str, Any]:
    if not echantillon:
        return {"regle": regle_nom, "statut": "INSUFFISANT", "taux": 0.0}
    ok = sum(1 for e in echantillon if bool(regle_fn(e)) == bool(oracle_cible(e)))
    taux = ok / len(echantillon)
    if taux == 1.0:
        statut = "TRANSFERE_PERIMETRE"
    elif taux == 0.0:
        statut = "TRANSFERT_REFUTE"
    else:
        statut = "TRANSFERT_PARTIEL"
    return {"regle": regle_nom, "statut": statut, "reussies": ok, "total": len(echantillon), "taux": round(taux, 4)}
