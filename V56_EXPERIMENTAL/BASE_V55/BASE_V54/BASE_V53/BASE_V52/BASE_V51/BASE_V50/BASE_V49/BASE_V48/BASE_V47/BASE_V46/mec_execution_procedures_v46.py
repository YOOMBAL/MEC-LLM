"""
mec_execution_procedures_v46.py — MEC-LLM V46 : Exécution contrôlée
====================================================================
Vérifie les préconditions et localise exactement l'étape en échec.
"""
from __future__ import annotations

from typing import Any, Callable


def executer_procedure(
    proc: dict[str, Any],
    contexte: dict[str, Any],
    fonctions: dict[str, Callable[[dict[str, Any]], Any]],
) -> dict[str, Any]:
    manquantes = [p for p in proc.get("preconditions", []) if p not in contexte]
    if manquantes:
        return {"statut": "ECHEC_PRECONDITION", "etape_echec": None, "manquantes": manquantes}
    trace: list[str] = []
    for etape in proc.get("etapes", []):
        fn = fonctions.get(etape)
        if fn is None:
            return {"statut": "ECHEC_ETAPE_INCONNUE", "etape_echec": etape, "trace": trace}
        try:
            contexte["dernier_resultat"] = fn(contexte)
            trace.append(etape)
        except Exception as exc:
            return {"statut": "ECHEC_EXECUTION", "etape_echec": etape, "erreur": str(exc), "trace": trace}
    return {"statut": "REUSSI", "resultat": contexte.get("dernier_resultat"), "trace": trace}
