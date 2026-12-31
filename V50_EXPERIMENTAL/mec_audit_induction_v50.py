"""
mec_audit_induction_v50.py — MEC-LLM V50 : M07 Scellement & M12 Audit indépendant
==================================================================================
"""
from __future__ import annotations

import hashlib
import json
from typing import Any


def sceller_v50(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


def auditer_loi(loi: dict[str, Any]) -> bool:
    if loi.get("type") in ("ARITHMETIQUE", "GEOMETRIQUE", "QUADRATIQUE", "CUBIQUE"):
        return loi.get("prediction") is not None
    return loi.get("prediction") is None
