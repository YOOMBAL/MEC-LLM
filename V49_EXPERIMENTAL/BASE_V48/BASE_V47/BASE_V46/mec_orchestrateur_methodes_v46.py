"""
mec_orchestrateur_methodes_v46.py — MEC-LLM V46 : Orchestrateur intégré
========================================================================
"""
from __future__ import annotations

from typing import Any, Callable

from mec_apprentissage_erreurs_v46 import reviser_methode_apres_echec
from mec_execution_procedures_v46 import executer_procedure


def executer_avec_revision(
    methode: dict[str, Any],
    contexte: dict[str, Any],
    fonctions: dict[str, Callable[[dict[str, Any]], Any]],
    fallback_etape: str | None = None,
) -> dict[str, Any]:
    res = executer_procedure(methode, contexte, fonctions)
    if res["statut"] == "REUSSI":
        return {"resultat": res, "methode": methode, "revisee": False}
    if fallback_etape and res.get("etape_echec"):
        m_rev = reviser_methode_apres_echec(methode, res["etape_echec"], fallback_etape, res.get("erreur", "echec"))
        res2 = executer_procedure(m_rev, contexte, fonctions)
        return {"resultat": res2, "methode": m_rev, "revisee": True}
    return {"resultat": res, "methode": methode, "revisee": False}
