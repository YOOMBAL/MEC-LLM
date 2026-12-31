"""
mec_semantique_v37.py — MEC-LLM V37 : Identification sémantique
================================================================
Identifie les unités de sens, concepts et équivalences simples sans jamais
fusionner deux sens distincts d'un mot polysémique.
"""
from __future__ import annotations

import re
from typing import Any

SYNONYMES_EXACTS = {
    "automobile": "voiture",
    "véhicule": "voiture",
    "felin": "félin",
    "oiseaux": "oiseau",
}


def normaliser_concept(mot: str) -> str:
    m = mot.strip().lower().rstrip(".,!?;:")
    return SYNONYMES_EXACTS.get(m, m)


def extraire_unites_sens(phrase: str) -> dict[str, Any]:
    p = phrase.strip().rstrip(".!?")
    mots = [normaliser_concept(w) for w in re.findall(r"[A-Za-zÀ-ÿ]+", p) if len(w) > 2]
    negation = bool(re.search(r"\b(ne|n'|pas|plus|jamais|aucun|aucune)\b", p.lower()))
    return {
        "phrase": phrase.strip(),
        "concepts": list(dict.fromkeys(mots)),
        "negation": negation,
        "est_question": phrase.strip().endswith("?"),
    }
