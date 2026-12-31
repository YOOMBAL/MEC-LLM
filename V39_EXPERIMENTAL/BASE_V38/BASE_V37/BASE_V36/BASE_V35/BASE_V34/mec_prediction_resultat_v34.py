"""
mec_prediction_resultat_v34.py — MEC-LLM V34 : Comparaison prévision / résultat
================================================================================
Scelle la prévision par SHA-256 avant l'exécution, puis compare au résultat réel.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any


def sceller_prevision(decision: dict[str, Any]) -> dict[str, Any]:
    payload = {
        "action_id": decision.get("action_id"),
        "gain_attendu": decision.get("gain_attendu", 0),
        "cout_attendu": decision.get("cout_attendu", 0),
        "duree_attendue": decision.get("duree_attendue", 0),
    }
    sha = hashlib.sha256(json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    return {**payload, "sha256_prevision": sha}


def comparer_prevision_resultat(prevision: dict[str, Any], resultat: dict[str, Any]) -> dict[str, Any]:
    if resultat.get("statut") != "EXECUTEE":
        return {
            "conforme": False,
            "type_ecart": "ACTION_NON_EXECUTEE",
            "detail": f"statut={resultat.get('statut')} raison={resultat.get('raison')}",
        }
    ok = (
        resultat.get("gain_reel") == prevision.get("gain_attendu")
        and resultat.get("cout_reel") == prevision.get("cout_attendu")
        and resultat.get("duree_reelle") == prevision.get("duree_attendue")
    )
    return {
        "conforme": ok,
        "type_ecart": "AUCUN" if ok else "ECART_EFFET",
        "detail": "prevision exacte" if ok else "difference entre effet prevu et observe",
    }
