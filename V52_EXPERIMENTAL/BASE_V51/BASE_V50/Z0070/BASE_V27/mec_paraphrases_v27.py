"""
mec_paraphrases_v27.py — MEC-LLM V27 : Paraphrases et équivalence sémantique
=============================================================================
Normalise des formulations françaises différentes vers une forme canonique
(sujet, relation, objet) en conservant la trace de la règle appliquée.
"""
from __future__ import annotations

import re
from typing import Any


def _nettoyer(gn: str) -> str:
    t = gn.strip().rstrip(".!?").strip()
    t = re.sub(r"^(le |la |les |l'|un |une |des |ce |cet |cette |ces |son |sa |ses |au |aux |du |de la |de l')", "", t)
    return t.strip()


def normaliser_paraphrase(phrase: str) -> dict[str, Any]:
    """
    Transforme une formulation française en triplet canonique si reconnue.
    Exemples :
      - "Le mécanicien possède une voiture." -> (mécanicien, possede_propriete, voiture)
      - "La voiture appartient au mécanicien." -> (mécanicien, possede_propriete, voiture)
      - "Cette voiture est celle du mécanicien." -> (mécanicien, possede_propriete, voiture)
      - "La voiture est la propriété du mécanicien." -> (mécanicien, possede_propriete, voiture)
      - "Le mécanicien détient une voiture." -> (mécanicien, possede_propriete, voiture)
    """
    brute = phrase.strip()
    p = brute.rstrip(".!?").strip().lower()

    # 1. "X appartient à/au/aux Y" -> Y possede X
    m = re.match(r"^(.+?)\s+appartient\s+(?:à|au|aux)\s+(.+)$", p)
    if m:
        return {
            "phrase": brute,
            "sujet": _nettoyer(m.group(2)),
            "relation": "possede_propriete",
            "objet": _nettoyer(m.group(1)),
            "regle": "PARAPHRASE_APPARTIENT_A",
            "reconnu": True,
        }

    # 2. "X est celui/celle/la propriété de/du/des/d' Y" -> Y possede X
    m = re.match(r"^(.+?)\s+(?:est celui|est celle|est la propriété|est la propriete)\s+(?:du|de la|de l'|des|de)\s+(.+)$", p)
    if m:
        return {
            "phrase": brute,
            "sujet": _nettoyer(m.group(2)),
            "relation": "possede_propriete",
            "objet": _nettoyer(m.group(1)),
            "regle": "PARAPHRASE_EST_CELLE_DE",
            "reconnu": True,
        }

    # 3. "X possède/possèdent/détient/detient/a/dispose de Y" -> X possede Y
    m = re.match(r"^(.+?)\s+(?:possède|possede|possèdent|possedent|détient|detient|dispose d'|dispose de|dispose du|dispose de la|a)\s+(?:un |une |des |le |la |l'|les |du |de la )?(.+)$", p)
    if m:
        return {
            "phrase": brute,
            "sujet": _nettoyer(m.group(1)),
            "relation": "possede_propriete",
            "objet": _nettoyer(m.group(2)),
            "regle": "PARAPHRASE_POSSESSION_DIRECTE",
            "reconnu": True,
        }

    return {
        "phrase": brute,
        "sujet": None,
        "relation": None,
        "objet": None,
        "regle": "AUCUNE",
        "reconnu": False,
    }


def sont_equivalentes(phrase_a: str, phrase_b: str) -> dict[str, Any]:
    """Compare la forme canonique de deux phrases françaises."""
    a = normaliser_paraphrase(phrase_a)
    b = normaliser_paraphrase(phrase_b)
    if not a["reconnu"] or not b["reconnu"]:
        return {"equivalentes": False, "statut": "INSUFFISANT", "a": a, "b": b}
    meme = (a["sujet"], a["relation"], a["objet"]) == (b["sujet"], b["relation"], b["objet"])
    return {
        "equivalentes": meme,
        "statut": "EQUIVALENT" if meme else "DISTINCT",
        "canonique_a": (a["sujet"], a["relation"], a["objet"]),
        "canonique_b": (b["sujet"], b["relation"], b["objet"]),
        "regles": [a["regle"], b["regle"]],
    }
