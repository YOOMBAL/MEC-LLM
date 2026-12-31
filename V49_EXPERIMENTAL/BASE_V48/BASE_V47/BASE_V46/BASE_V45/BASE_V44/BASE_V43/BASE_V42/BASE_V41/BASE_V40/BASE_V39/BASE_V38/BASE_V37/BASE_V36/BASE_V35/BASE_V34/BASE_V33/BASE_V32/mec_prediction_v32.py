"""
mec_prediction_v32.py — MEC-LLM V32 : Prédiction scellée
=========================================================
Produit une prédiction avec statut, hypothèses utilisées, incertitude
et empreinte SHA-256 avant révélation des résultats.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

from mec_modele_monde_v32 import ModeleMondeV32


def predire(
    modele: ModeleMondeV32,
    entite_id: str,
    cle: str,
    regle: dict[str, Any] | None = None,
) -> dict[str, Any]:
    if entite_id not in modele.entites:
        res = {"entite": entite_id, "cle": cle, "prediction": None, "statut": "INCONNU",
               "raison": "entite absente du modele"}
    elif regle is None:
        val = modele.entites[entite_id]["proprietes"].get(cle)
        if val is None:
            res = {"entite": entite_id, "cle": cle, "prediction": None, "statut": "INSUFFISANT",
                   "raison": "propriete inconnue sans regle"}
        else:
            res = {"entite": entite_id, "cle": cle, "prediction": val, "statut": "PERSISTANCE",
                   "raison": "aucune regle de changement : etat suppose persistant"}
    else:
        cond_cle = regle["si_cle"]
        cond_val = regle["si_val"]
        if modele.entites[entite_id]["proprietes"].get(cond_cle) == cond_val:
            res = {"entite": entite_id, "cle": cle, "prediction": regle["alors_val"],
                   "statut": "PREDIT_PAR_REGLE", "regle": regle["nom"]}
        else:
            res = {"entite": entite_id, "cle": cle,
                   "prediction": modele.entites[entite_id]["proprietes"].get(cle),
                   "statut": "REGLE_NON_APPLICABLE", "regle": regle["nom"]}

    sha = hashlib.sha256(json.dumps(res, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    res["sha256_prediction"] = sha
    return res
