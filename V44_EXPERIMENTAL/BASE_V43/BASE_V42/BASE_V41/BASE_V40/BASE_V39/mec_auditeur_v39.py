"""
mec_auditeur_v39.py — MEC-LLM V39 : Auditeur indépendant
=========================================================
Vérifie :
  - l'intégrité SHA-256 de chaque trace cognitive ;
  - qu'une action simulée n'est jamais déclarée réellement exécutée ;
  - l'existence d'une raison explicite pour toute abstention.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any


def auditer_trace(trace: dict[str, Any]) -> dict[str, Any]:
    anomalies: list[str] = []
    copie = {k: v for k, v in trace.items() if k != "sha256"}
    attendu = hashlib.sha256(json.dumps(copie, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    if trace.get("sha256") != attendu:
        anomalies.append("sha256_invalide")
    act = trace.get("action")
    if isinstance(act, dict) and act.get("statut") == "SIMULEE" and act.get("reellement_executee") is True:
        anomalies.append("simulation_presentee_comme_reelle")
    if trace.get("statut_global") == "ABSTENTION_JUSTIFIEE" and not trace.get("abstention_raison"):
        anomalies.append("abstention_sans_raison")
    return {"conforme": len(anomalies) == 0, "anomalies": anomalies}
