"""
mec_tests_aveugles_v44.py — MEC-LLM V44 : Scellement & séparation des données
==============================================================================
"""
from __future__ import annotations

import hashlib
import json
from typing import Any


def sceller(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
