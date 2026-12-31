"""
M04 — mec_quantificateurs_v54.py
Composition des quantificateurs et distinction quantité individuelle vs totale.
"""
from __future__ import annotations


def analyser_quantificateurs(texte: str) -> dict:
    tl = (texte or "").lower()
    trouves: list[str] = []
    for k in ("tous", "aucun", "certains", "chacun", "chaque", "ensemble", "au total", "individuellement", "par personne", "exactement"):
        if k in tl:
            trouves.append(k)

    portee_globale = "TOTAL" if ("au total" in tl or "ensemble" in tl) else ("INDIVIDUEL" if ("chacun" in tl or "chaque" in tl or "par personne" in tl or "individuellement" in tl) else "NON_SPECIFIE")
    return {"quantificateurs": trouves, "portee_globale": portee_globale}


def agreger_quantites(valeur_unitaire: int | float, nb_entites: int, portee: str) -> dict:
    if portee == "INDIVIDUEL":
        return {"total": valeur_unitaire * nb_entites, "unitaire": valeur_unitaire, "nb_entites": nb_entites}
    return {"total": valeur_unitaire, "unitaire": valeur_unitaire / nb_entites if nb_entites else None, "nb_entites": nb_entites}
