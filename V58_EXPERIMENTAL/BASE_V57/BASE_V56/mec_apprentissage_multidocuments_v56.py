"""
M07 — mec_apprentissage_multidocuments_v56.py
Rapprochement de plusieurs documents complémentaires sans fusionner les contradictions.
"""
from __future__ import annotations


def fusionner_definitions(defs: list[dict]) -> dict:
    sources = sorted({d["source_id"] for d in defs if d.get("source_id")})
    valeurs = sorted({d["valeur"] for d in defs if "valeur" in d})
    if len(valeurs) > 1:
        return {"statut": "CONFLIT_CONSERVE", "valeurs": valeurs, "sources": sources}
    return {"statut": "CONSOLIDE", "valeur": valeurs[0] if valeurs else None, "sources": sources}
