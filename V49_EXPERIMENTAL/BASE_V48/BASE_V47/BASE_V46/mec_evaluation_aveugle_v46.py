"""
mec_evaluation_aveugle_v46.py — MEC-LLM V46 : Scellement & statut externe
==========================================================================
"""
from __future__ import annotations

import hashlib
import json
from typing import Any


def sceller_v46(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


def statut_externe_v46() -> dict[str, Any]:
    return {"evaluation_externe": "NON_REALISEE", "protocole_prepare": True}
