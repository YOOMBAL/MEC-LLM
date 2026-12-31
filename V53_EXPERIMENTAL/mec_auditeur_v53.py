"""
M12 — mec_auditeur_v53.py
Audit indépendant de la chaîne sémantique et scellement SHA-256.
"""
from __future__ import annotations

import hashlib
import json

from mec_fidelite_v53 import verifier_fidelite_v53


def sceller_v53(obj: dict) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def auditer_v53(texte: str, rep: dict, resultat_res: dict) -> dict:
    fid = verifier_fidelite_v53(texte, rep)
    anomalies = list(fid["anomalies"])
    if resultat_res.get("statut") == "RESOLU" and not rep.get("contraintes"):
        anomalies.append("RESOLUTION_SANS_CONTRAINTE")
    return {
        "audit_ok": len(anomalies) == 0,
        "anomalies": sorted(set(anomalies)),
        "sceau": sceller_v53({"texte": texte, "rep": rep, "anomalies": anomalies}),
    }
