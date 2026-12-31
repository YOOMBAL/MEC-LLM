"""
mec_evaluation_aveugle_v43.py — MEC-LLM V43 : Scellement & évaluation séparée
==============================================================================
Sépare les prédictions scellées (SHA-256) des vérités de référence.
Note : l'évaluation par un tiers humain externe est NON RÉALISÉE — PROTOCOLE PRÉPARÉ.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any


def sceller_predictions(predictions: dict[str, Any]) -> str:
    return hashlib.sha256(json.dumps(predictions, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


def evaluer_predictions(predictions: dict[str, Any], verites: dict[str, Any]) -> dict[str, Any]:
    exact = sum(1 for k, v in verites.items() if predictions.get(k) == v)
    return {"exact": exact, "total": len(verites), "evaluation_externe_tiers": "NON_REALISEE_PROTOCOLE_PREPARE"}
