"""
M12 — mec_auditeur_v56.py
Audit indépendant des concepts, sources, révisions et transferts + SHA-256.
"""
from __future__ import annotations

import hashlib
import json


def sceller_v56(obj: dict) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def auditer_concepts(concepts: list[dict]) -> dict:
    anomalies = []
    for c in concepts:
        if c.get("statut") == "CONCEPT_VALIDE" and not c.get("sources"):
            anomalies.append("CONCEPT_VALIDE_SANS_SOURCE")
    return {"audit_ok": len(anomalies) == 0, "anomalies": anomalies, "sceau": sceller_v56({"n": len(concepts), "a": anomalies})}
