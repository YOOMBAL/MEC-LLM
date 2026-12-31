"""
mec_coreference_v38.py — MEC-LLM V38 : Références et coréférence
=================================================================
Résout il/elle/l'/celui-ci/celle-ci ou signale AMBIGU si plusieurs candidats.
"""
from __future__ import annotations

from typing import Any

GENRES = {
    "moussa": "M", "ordinateur": "M", "projet": "M", "python": "M",
    "ami": "M", "professeur": "M", "voiture": "F", "application": "F",
    "maison": "F", "equipe": "F", "équipe": "F",
}


def resoudre_reference(pronom: str, entites: list[str]) -> dict[str, Any]:
    p = pronom.strip().lower()
    if p in ("il", "lui", "celui-ci"):
        g = "M"
    elif p in ("elle", "celle-ci"):
        g = "F"
    elif p in ("l'", "le", "la"):
        # Référence objet : dernier élément mentionné autre que le premier sujet
        if len(entites) >= 2:
            return {"pronom": pronom, "statut": "RESOLU", "referent": entites[-1]}
        return {"pronom": pronom, "statut": "INCONNU", "referent": None}
    else:
        return {"pronom": pronom, "statut": "INCONNU", "referent": None}

    candidats = list(dict.fromkeys(e for e in entites if GENRES.get(e.lower()) == g))
    if len(candidats) == 1:
        return {"pronom": pronom, "statut": "RESOLU", "referent": candidats[0]}
    if len(candidats) > 1:
        return {"pronom": pronom, "statut": "AMBIGU", "referent": None, "candidats": candidats}
    return {"pronom": pronom, "statut": "INCONNU", "referent": None}
