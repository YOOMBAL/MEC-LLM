"""
M02 — mec_composition_semantique_v53.py
Composition sémantique : associe les bornes à leur portée
(total, par_personne, par_jour, unitaire).
"""
from __future__ import annotations

from mec_quantites_v53 import extraire_bornes


def detecter_portee(texte: str, position: list[int] | None = None) -> str:
    t = (texte or "").lower()
    fenetre = t
    if position and len(position) == 2:
        debut = max(0, position[0] - 25)
        fin = min(len(t), position[1] + 35)
        fenetre = t[debut:fin]
    if "par personne" in fenetre:
        return "PAR_PERSONNE"
    if "par jour" in fenetre:
        return "PAR_JOUR"
    if "par unité" in fenetre or "par unite" in fenetre or "unitaire" in fenetre:
        return "UNITAIRE"
    if "au total" in fenetre or "total" in fenetre:
        return "TOTAL"
    return "NON_SPECIFIEE"


def composer_contraintes(texte: str) -> list[dict]:
    bornes = extraire_bornes(texte)
    res = []
    for b in bornes:
        portee = detecter_portee(texte, b["position"])
        res.append({**b, "portee": portee})
    return res
