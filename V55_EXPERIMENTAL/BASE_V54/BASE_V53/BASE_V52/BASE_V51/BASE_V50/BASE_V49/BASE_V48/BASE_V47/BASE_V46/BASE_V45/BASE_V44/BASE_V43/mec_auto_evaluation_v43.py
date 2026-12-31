"""
mec_auto_evaluation_v43.py — MEC-LLM V43 : Auto-évaluation des connaissances
=============================================================================
Classe chaque connaissance selon 7 statuts explicites. Une information absente
n'est JAMAIS considérée comme fausse (elle est classée INCONNU).
"""
from __future__ import annotations

from typing import Any


def evaluer_connaissance(base: dict[str, dict[str, Any]], cle: str) -> dict[str, Any]:
    if cle not in base:
        return {"cle": cle, "statut": "INCONNU", "est_faux": False, "incertitude": 1.0}
    info = base[cle]
    if info.get("contradiction"):
        return {"cle": cle, "statut": "CONTRADICTOIRE", "incertitude": 0.9}
    if info.get("statut") == "HYPOTHESE":
        return {"cle": cle, "statut": "HYPOTHESE", "incertitude": 0.6}
    if not info.get("definition"):
        return {"cle": cle, "statut": "CONNU_MAIS_INCOMPLET", "incertitude": 0.4}
    return {"cle": cle, "statut": "CONNU_ET_JUSTIFIE", "incertitude": 0.1}
