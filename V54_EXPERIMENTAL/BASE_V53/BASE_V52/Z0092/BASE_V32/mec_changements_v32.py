"""
mec_changements_v32.py — MEC-LLM V32 : Compréhension des changements
===================================================================
Compare deux états du monde et distingue :
  apparition, disparition, devenu_visible, changement_propriete, deplacement.
"""
from __future__ import annotations

from typing import Any

from mec_modele_monde_v32 import ModeleMondeV32


def detecter_changements(avant: ModeleMondeV32, apres: ModeleMondeV32) -> list[dict[str, Any]]:
    changements: list[dict[str, Any]] = []
    ids_avant = set(avant.entites.keys())
    ids_apres = set(apres.entites.keys())

    for eid in sorted(ids_apres - ids_avant):
        changements.append({"entite": eid, "type": "apparition", "t1": avant.instant, "t2": apres.instant})
    for eid in sorted(ids_avant - ids_apres):
        changements.append({"entite": eid, "type": "disparition", "t1": avant.instant, "t2": apres.instant})

    for eid in sorted(ids_avant & ids_apres):
        e1 = avant.entites[eid]
        e2 = apres.entites[eid]
        if not e1["visible"] and e2["visible"]:
            changements.append({"entite": eid, "type": "devenu_visible", "t1": avant.instant, "t2": apres.instant})
            continue
        p1, p2 = e1["proprietes"], e2["proprietes"]
        for cle in sorted(set(p1.keys()) | set(p2.keys())):
            if p1.get(cle) != p2.get(cle):
                t = "deplacement" if cle == "position" else "changement_propriete"
                changements.append({
                    "entite": eid, "type": t, "cle": cle,
                    "avant": p1.get(cle), "apres": p2.get(cle),
                    "t1": avant.instant, "t2": apres.instant,
                })
    return changements
