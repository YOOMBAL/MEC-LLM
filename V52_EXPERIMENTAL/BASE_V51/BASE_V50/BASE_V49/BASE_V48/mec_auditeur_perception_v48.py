"""
mec_auditeur_perception_v48.py — MEC-LLM V48 : M12 Audit indépendant & SHA-256
===============================================================================
"""
from __future__ import annotations

import hashlib
import json
from typing import Any


def auditer_observation(obs: dict[str, Any]) -> bool:
    return bool(obs.get("id") and obs.get("source") and "instant" in obs and "statut" in obs)


def sceller_v48(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
