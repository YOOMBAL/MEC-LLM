"""
mec_decouverte_regles_v30.py — MEC-LLM V30 : Découverte de règles
==================================================================
Propose des règles candidates à partir d'observations structurées.
Ne généralise JAMAIS automatiquement une répétition en règle universelle.
"""
from __future__ import annotations

from typing import Any


def decouvrir_regle_classe(
    observations: list[dict[str, Any]],
    classe_cible: str,
    propriete: str,
    seuil_support: int = 3,
) -> dict[str, Any]:
    """
    Chaque observation : {sujet, classe, propriete, valeur (bool), id?}.
    Retourne une règle candidate avec support, précision, contre-exemples et statut.
    """
    pertinentes = [
        o for o in observations
        if o["classe"] == classe_cible and o["propriete"] == propriete
    ]
    # Déduplication par sujet : un sujet contradictoire est un contre-exemple
    par_sujet: dict[str, set[bool]] = {}
    for o in pertinentes:
        par_sujet.setdefault(o["sujet"], set()).add(bool(o["valeur"]))

    positifs: list[str] = []
    contre_exemples: list[str] = []
    contradictoires: list[str] = []
    for sujet, vals in sorted(par_sujet.items()):
        if len(vals) > 1:
            contradictoires.append(sujet)
            contre_exemples.append(sujet)
        elif True in vals:
            positifs.append(sujet)
        else:
            contre_exemples.append(sujet)

    support = len(positifs) + len(contre_exemples)
    precision = len(positifs) / support if support else 0.0

    if support < seuil_support:
        statut = "CONNAISSANCE_INSUFFISANTE"
        raison = f"support {support} < seuil {seuil_support}"
    elif contradictoires:
        statut = "CONNAISSANCE_CONTREDITE"
        raison = f"observations contradictoires sur {contradictoires}"
    elif contre_exemples:
        statut = "REGLE_CANDIDATE"
        raison = f"exceptions detectees ({len(contre_exemples)} contre-exemples), precision={precision:.2f}"
    else:
        statut = "HYPOTHESE"
        raison = "regularite observee sans contre-exemple ; validation humaine ou test aveugle requis"

    return {
        "classe": classe_cible,
        "propriete": propriete,
        "support": support,
        "positifs": positifs,
        "contre_exemples": contre_exemples,
        "contradictoires": contradictoires,
        "precision": round(precision, 4),
        "statut": statut,
        "universelle": False,
        "raison": raison,
    }
