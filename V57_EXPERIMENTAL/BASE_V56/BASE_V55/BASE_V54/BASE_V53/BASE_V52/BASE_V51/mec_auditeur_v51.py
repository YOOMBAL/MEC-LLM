"""
mec_auditeur_v51.py — MEC-LLM V51 : M12 Auditeur indépendant & SHA-256
=======================================================================
"""
from __future__ import annotations

import hashlib
import json
from typing import Any


def sceller_v51(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


def auditer_solution_contraintes(sol: dict[str, Any] | None, max_cout: float, min_qualite: float) -> bool:
    if sol is None:
        return True
    return sol.get("cout", 999) <= max_cout and sol.get("qualite", 0) >= min_qualite
