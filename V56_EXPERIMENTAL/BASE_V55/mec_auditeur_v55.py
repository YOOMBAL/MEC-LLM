"""
M12 — mec_auditeur_v55.py
Audit indépendant de provenance, de classification épistémique et d'abstention.
"""
from __future__ import annotations

import hashlib
import json


def sceller_v55(obj: dict) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def auditer_connaissances(connaissances: list[dict]) -> dict:
    anomalies: list[str] = []
    for k in connaissances:
        if k.get("statut_validation") == "FAIT_VALIDE":
            if not k.get("doc_id") or not k.get("passage"):
                anomalies.append("FAIT_VALIDE_SANS_PROVENANCE")
            if k.get("classe_epistemique") != "FAIT_EXPLICITE":
                anomalies.append("PROMOTION_EPSTEMIQUE_ABUSIVE")
    return {
        "audit_ok": len(anomalies) == 0,
        "anomalies": sorted(set(anomalies)),
        "sceau": sceller_v55({"nb": len(connaissances), "anomalies": anomalies}),
    }
