"""
mec_trace_cognitive_v39.py — MEC-LLM V39 : Traçabilité cognitive
=================================================================
Produit une trace structurée scellable SHA-256 pour chaque tâche.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any


def construire_trace(
    demande: str,
    interpretation: dict[str, Any],
    etat_snapshot: dict[str, Any],
    plan: dict[str, Any] | None,
    action: dict[str, Any] | None,
    apprentissage: dict[str, Any] | None,
    reponse_finale: str,
    statut_global: str,
) -> dict[str, Any]:
    trace = {
        "demande_initiale": demande,
        "interpretation": interpretation,
        "intentions": etat_snapshot.get("intentions", []),
        "elements_etat": etat_snapshot.get("elements", {}),
        "contradictions": etat_snapshot.get("contradictions", []),
        "plan": plan,
        "action": action,
        "apprentissage": apprentissage,
        "abstention_raison": etat_snapshot.get("abstention_raison"),
        "reponse_finale": reponse_finale,
        "statut_global": statut_global,
    }
    trace["sha256"] = hashlib.sha256(
        json.dumps(trace, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()
    return trace
