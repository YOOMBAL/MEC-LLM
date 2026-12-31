"""
mec_auditeur_v34.py — MEC-LLM V34 : Auditeur indépendant
=========================================================
Reconstruit et vérifie les empreintes SHA-256 des prévisions dans le journal
d'une mission et rend un verdict indépendant :
  REUSSITE_DEMONTREE, REUSSITE_PARTIELLE, ECHEC, INSUFFISAMMENT_DOCUMENTE.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any


def auditer_mission(rapport: dict[str, Any]) -> dict[str, Any]:
    journal = rapport.get("journal", [])
    sha_ok = True
    for entree in journal:
        prev = entree.get("prevision", {})
        sans_sha = {k: v for k, v in prev.items() if k != "sha256_prevision"}
        calc = hashlib.sha256(
            json.dumps(sans_sha, ensure_ascii=False, sort_keys=True).encode("utf-8")
        ).hexdigest()
        if calc != prev.get("sha256_prevision"):
            sha_ok = False
            break

    etat = rapport.get("etat_final", {})
    if not sha_ok:
        verdict = "INSUFFISAMMENT_DOCUMENTE"
    elif rapport.get("statut") == "MISSION_REUSSIE" and etat.get("objectif_atteint") and etat.get("securite_ok"):
        verdict = "REUSSITE_DEMONTREE"
    elif etat.get("progres", 0) > 0:
        verdict = "REUSSITE_PARTIELLE"
    else:
        verdict = "ECHEC"
    return {"verdict": verdict, "sha256_intacts": sha_ok, "nb_etapes": len(journal)}
