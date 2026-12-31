"""
mec_apprentissage_erreurs_v46.py — MEC-LLM V46 : Apprentissage par les erreurs
===============================================================================
Crée une nouvelle version candidate d'une méthode après échec sans écraser l'historique.
"""
from __future__ import annotations

from typing import Any


def reviser_methode_apres_echec(
    methode: dict[str, Any],
    etape_echec: str,
    nouvelle_etape: str,
    raison: str,
) -> dict[str, Any]:
    hist = list(methode.get("historique", []))
    hist.append({"anciennes_etapes": list(methode["etapes"]), "etape_echec": etape_echec, "raison": raison})
    nouvelles_etapes = [nouvelle_etape if e == etape_echec else e for e in methode["etapes"]]
    return {**methode, "etapes": nouvelles_etapes, "historique": hist, "statut": "METHODE_CANDIDATE"}
