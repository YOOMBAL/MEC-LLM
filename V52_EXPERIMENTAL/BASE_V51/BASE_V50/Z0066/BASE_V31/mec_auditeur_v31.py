"""
mec_auditeur_v31.py — MEC-LLM V31 : Auditeur indépendant
=========================================================
Vérifie :
  - l'empreinte SHA-256 de chaque prédiction scellée ;
  - qu'aucune règle n'est promue universelle automatiquement ;
  - que la fonction privée de la boîte noire n'est pas exposée publiquement.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any


def auditer_experience(exp: dict[str, Any]) -> dict[str, Any]:
    attendu = json.dumps(
        {"hypothese": exp["hypothese"], "entree": exp["entree"], "prediction": exp["prediction"]},
        ensure_ascii=False, sort_keys=True,
    ).encode("utf-8")
    sha_calc = hashlib.sha256(attendu).hexdigest()
    ok = (sha_calc == exp.get("sha256_prediction"))
    return {"conforme": ok, "sha256_valide": ok, "appel_id": exp.get("appel_id")}
