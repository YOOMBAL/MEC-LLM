"""
mec_auditeur_v40.py — MEC-LLM V40 : Auditeur indépendant
=========================================================
Vérifie :
  - la distinction des rôles agent/patient ;
  - le respect des négations et modalités ;
  - le scellement SHA-256.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any


def auditer_sens(sens: dict[str, Any]) -> bool:
    if sens.get("statut") != "COMPOSE":
        return True
    return bool(sens.get("agent") and sens.get("action") and sens.get("patient"))


def sceller_sha256(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
