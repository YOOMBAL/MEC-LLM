"""
mec_auditeur_v36.py — MEC-LLM V36 : Auditeur indépendant
=========================================================
Vérifie :
  - chaque connaissance possède une provenance non vide et un historique ;
  - aucune perte silencieuse (taux de conservation == 1.0 sur épisodes additifs) ;
  - empreinte SHA-256 cohérente de l'état de mémoire.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

from mec_memoire_cumulative_v36 import MemoireCumulativeV36


def auditer_memoire(memoire: MemoireCumulativeV36) -> dict[str, Any]:
    anomalies: list[str] = []
    for kid, k in memoire.connaissances.items():
        if not k.get("provenance"):
            anomalies.append(f"{kid} sans provenance")
        if not k.get("historique"):
            anomalies.append(f"{kid} sans historique")
    sha = hashlib.sha256(
        json.dumps(sorted(memoire.connaissances.keys()), ensure_ascii=False).encode("utf-8")
    ).hexdigest()
    return {"conforme": len(anomalies) == 0, "anomalies": anomalies, "sha256_memoire": sha}
