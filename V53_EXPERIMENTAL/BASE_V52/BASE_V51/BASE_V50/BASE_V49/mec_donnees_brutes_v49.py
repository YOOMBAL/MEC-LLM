"""
mec_donnees_brutes_v49.py — MEC-LLM V49 : M01 Données brutes & M02 Caractéristiques
====================================================================================
"""
from __future__ import annotations

from collections import Counter
from typing import Any


def conserver_donnee_brute(did: str, source: str, valeur: Any) -> dict[str, Any]:
    return {"id": did, "source": source, "brut": valeur, "statut": "DONNEE_BRUTE"}


def extraire_caracteristiques_texte(texte: str) -> dict[str, Any]:
    mots = [m.lower().strip(".,!?;:") for m in texte.split() if m.strip(".,!?;:")]
    return {
        "nb_caracteres": len(texte),
        "nb_mots": len(mots),
        "frequences": dict(Counter(mots)),
    }


def extraire_caracteristiques_serie(seq: list[float]) -> dict[str, Any]:
    ecarts = [round(seq[i + 1] - seq[i], 4) for i in range(len(seq) - 1)]
    return {"longueur": len(seq), "ecarts": ecarts, "constante_additive": len(set(ecarts)) == 1 and len(ecarts) > 0}
