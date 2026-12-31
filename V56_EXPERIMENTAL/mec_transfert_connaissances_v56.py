"""
M10 — mec_transfert_connaissances_v56.py
Transfert de connaissances inter-domaines avec vérification des conditions.
"""
from __future__ import annotations

COMPATIBILITE_DOMAINES = {
    ("Mathématiques", "Physique"): "TRANSFER_JUSTIFIE",
    ("Mathématiques", "Économie"): "TRANSFER_JUSTIFIE",
    ("Physique", "Électricité"): "TRANSFER_JUSTIFIE",
    ("Informatique", "Mathématiques"): "TRANSFER_PARTIEL",
}


def evaluer_transfert(dom_src: str, dom_dst: str, conditions_satisfaites: bool) -> dict:
    if dom_src == dom_dst:
        return {"statut": "MEME_DOMAINE", "autorise": True}
    if not conditions_satisfaites:
        return {"statut": "TRANSFERT_INCOMPATIBLE", "autorise": False}
    statut = COMPATIBILITE_DOMAINES.get((dom_src, dom_dst), "TRANSFERT_HYPOTHETIQUE")
    return {"statut": statut, "autorise": statut in ("TRANSFER_JUSTIFIE", "TRANSFER_PARTIEL")}
