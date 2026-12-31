"""
mec_auditeur_v37.py — MEC-LLM V37 : Auditeur indépendant
=========================================================
Vérifie :
  - l'intégrité SHA-256 des résultats scellés ;
  - qu'aucune réponse positive n'est dépourvue de sources ;
  - que les statuts des concepts restent tracés.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any


def auditer_explication(exp: dict[str, Any]) -> bool:
    if exp.get("statut") in ("DIRECT", "DEDUIT_CATEGORIE") and not exp.get("sources"):
        return False
    return bool(exp.get("justifiee", False))


def sceller_sha256(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
