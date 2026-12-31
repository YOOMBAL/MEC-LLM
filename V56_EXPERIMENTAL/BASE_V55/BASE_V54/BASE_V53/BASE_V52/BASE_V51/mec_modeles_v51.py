"""
mec_modeles_v51.py — MEC-LLM V51 : M04 Modèles explicatifs & M05 Règles V50
============================================================================
"""
from __future__ import annotations

import os
import sys
from typing import Any

DOSSIER = os.path.dirname(os.path.abspath(__file__))
BASE_V50 = os.path.join(DOSSIER, "BASE_V50")
if BASE_V50 not in sys.path:
    sys.path.insert(0, BASE_V50)

from mec_lois_mathematiques_v50 import identifier_loi  # noqa: E402
from mec_regles_linguistiques_v50 import pluriel_fr  # noqa: E402


def construire_modele_explicatif(mid: str, faits: list[str], regle: str, origine: str) -> dict[str, Any]:
    return {
        "id": mid,
        "faits": list(faits),
        "regle": regle,
        "origine": origine,
        "statut": "EXPLICATION_PROPOSEE",
    }


def appliquer_induction_v50(seq: list[float]) -> dict[str, Any]:
    loi = identifier_loi(seq)
    loi["origine"] = "INDUITE_V50"
    return loi


def appliquer_morphologie_v50(mot: str) -> dict[str, Any]:
    res = pluriel_fr(mot)
    res["origine"] = "REGLE_V50"
    return res
