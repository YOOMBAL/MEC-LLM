"""
mec_resolution_v29.py — MEC-LLM V29 : Résolution de problèmes à contraintes
=============================================================================
Statuts possibles : RESOLU, INSOLUBLE, AMBIGU, INSUFFISANT.
Élimine les solutions incompatibles avec les contraintes positives, négatives
et temporelles. Refuse de fabriquer une solution si insoluble ou insuffisant.
"""
from __future__ import annotations

from typing import Any


def resoudre_probleme(
    nom: str,
    candidats: list[dict[str, Any]],
    contraintes_requises: dict[str, Any] | None = None,
    contraintes_interdites: dict[str, Any] | None = None,
    max_heure: int | None = None,
) -> dict[str, Any]:
    """Filtre les solutions candidates selon des contraintes explicites."""
    req = contraintes_requises or {}
    interd = contraintes_interdites or {}

    if not candidats:
        return {
            "probleme": nom, "statut": "INSUFFISANT", "solution": None,
            "retenus": [], "elimines": [],
            "justification": "aucune solution candidate documentee",
        }

    # Détection de contradiction directe entre contraintes requises et interdites
    for cle, val_req in req.items():
        if cle in interd and interd[cle] == val_req:
            return {
                "probleme": nom, "statut": "INSOLUBLE", "solution": None,
                "retenus": [], "elimines": [c.get("id") for c in candidats],
                "justification": f"contradiction entre contraintes sur '{cle}'={val_req}",
            }

    retenus: list[dict[str, Any]] = []
    elimines: list[dict[str, Any]] = []

    for cand in candidats:
        raisons: list[str] = []
        for cle, val_req in req.items():
            if cand.get(cle) != val_req:
                raisons.append(f"{cle}={cand.get(cle)} != requis {val_req}")
        for cle, val_int in interd.items():
            if cand.get(cle) == val_int:
                raisons.append(f"{cle}={cand.get(cle)} interdit")
        if max_heure is not None and cand.get("heure") is not None and cand["heure"] > max_heure:
            raisons.append(f"heure={cand['heure']} > max {max_heure}")

        if raisons:
            elimines.append({"id": cand["id"], "raisons": raisons})
        else:
            retenus.append(cand)

    if len(retenus) == 1:
        return {
            "probleme": nom, "statut": "RESOLU", "solution": retenus[0]["id"],
            "retenus": [retenus[0]["id"]], "elimines": elimines,
            "justification": f"seule solution compatible : {retenus[0]['id']}",
        }
    if len(retenus) > 1:
        return {
            "probleme": nom, "statut": "AMBIGU", "solution": None,
            "retenus": [r["id"] for r in retenus], "elimines": elimines,
            "justification": f"plusieurs solutions compatibles : {[r['id'] for r in retenus]}",
        }
    return {
        "probleme": nom, "statut": "INSOLUBLE", "solution": None,
        "retenus": [], "elimines": elimines,
        "justification": "aucune solution ne satisfait toutes les contraintes",
    }
