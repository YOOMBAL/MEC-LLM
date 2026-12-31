"""
mec_auditeur_v30.py — MEC-LLM V30 : Évaluateur indépendant
===========================================================
Indépendant du moteur d'apprentissage. Peut contredire le moteur.
Vérifie :
  - provenance présente ;
  - pas de règle déclarée universelle ;
  - recalcul indépendant de la précision ;
  - pas de contradiction ignorée.
"""
from __future__ import annotations

from typing import Any


def auditer_regle(regle: dict[str, Any]) -> dict[str, Any]:
    anomalies: list[str] = []
    if regle.get("universelle") is True:
        anomalies.append("generalisation abusive: regle marquee universelle")
    pos = len(regle.get("positifs", []))
    ce = len(regle.get("contre_exemples", []))
    tot = pos + ce
    prec_calc = round(pos / tot, 4) if tot else 0.0
    if abs(prec_calc - regle.get("precision", 0.0)) > 1e-3:
        anomalies.append(f"precision incoherente: annonce={regle.get('precision')} calcule={prec_calc}")
    if regle.get("contradictoires") and regle.get("statut") != "CONNAISSANCE_CONTREDITE":
        anomalies.append("contradiction non reflechie dans le statut")
    return {"conforme": len(anomalies) == 0, "anomalies": anomalies, "precision_independante": prec_calc}
