"""
M12 — mec_auditeur_v54.py
Audit indépendant et scellement SHA-256 pour MEC-LLM V54.
"""
from __future__ import annotations

import hashlib
import json


def sceller_v54(obj: dict) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def auditer_v54(resultat: dict) -> dict:
    anomalies: list[str] = []
    if resultat.get("statut") == "RESOLU" and not resultat.get("composition", {}).get("contraintes"):
        anomalies.append("RESOLUTION_SANS_CONTRAINTE")
    if resultat.get("statut") == "RESOLU" and not resultat.get("composition", {}).get("provenance", {}).get("texte_original"):
        anomalies.append("PROVENANCE_ABSENTE")
    return {
        "audit_ok": len(anomalies) == 0,
        "anomalies": anomalies,
        "sceau": sceller_v54({"statut": resultat.get("statut"), "respecte": resultat.get("respecte"), "anomalies": anomalies}),
    }
