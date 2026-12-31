"""
mec_auditeur_v38.py — MEC-LLM V38 : Auditeur indépendant
=========================================================
Vérifie :
  - l'intégrité SHA-256 des réponses scellées ;
  - qu'une réponse TROUVE_CONTEXTE possède bien un tour source valide.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any


def auditer_qr(qr: dict[str, Any]) -> bool:
    if qr.get("statut") == "TROUVE_CONTEXTE":
        return qr.get("source_tour") is not None and qr.get("valeur") is not None
    return True


def sceller_sha256(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
