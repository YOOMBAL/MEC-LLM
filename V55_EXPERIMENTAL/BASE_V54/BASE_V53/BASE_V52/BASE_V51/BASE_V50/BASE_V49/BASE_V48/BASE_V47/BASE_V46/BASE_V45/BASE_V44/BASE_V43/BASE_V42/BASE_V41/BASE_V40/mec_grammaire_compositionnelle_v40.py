"""
mec_grammaire_compositionnelle_v40.py — MEC-LLM V40 : Grammaire compositionnelle
=================================================================================
Analyse des phrases françaises en rôles grammaticaux explicites :
  - sujet (GN1), verbe/modal/négation, objet (GN2), destinataire, subordonnée causale.
"""
from __future__ import annotations

import re
from typing import Any

DETERMINANTS = {"le", "la", "les", "un", "une", "des", "ce", "cet", "cette", "ces", "son", "sa", "ses"}
MODAUX = {"pourrait", "peut", "pouvait", "doit", "devrait", "semble"}


def _nettoyer_gn(segment: str) -> str:
    mots = [m for m in segment.strip().split() if m.lower() not in DETERMINANTS]
    return " ".join(mots) if mots else segment.strip()


def analyser_phrase(phrase: str) -> dict[str, Any]:
    p = phrase.strip().rstrip(".!?")
    p_min = p.lower()

    # Découpage d'une subordonnée causale ("parce que / parce qu'")
    cause = None
    m_cause = re.split(r"\bparce\s+qu['e]\s*", p, maxsplit=1, flags=re.IGNORECASE)
    if len(m_cause) == 2:
        p = m_cause[0].strip()
        cause = m_cause[1].strip()
        p_min = p.lower()

    negation = bool(re.search(r"\bne\s+\w+\s+pas\b|\bn'[\wéèêë]+\s+pas\b", p_min))
    modalite = "CERTAIN"
    for mod in MODAUX:
        if re.search(rf"\b{mod}\b", p_min):
            modalite = "POSSIBLE" if mod in ("pourrait", "peut", "pouvait") else "OBLIGATION"
            break

    # Extraction de la structure SVO simple (avec négation et modal éventuels)
    nettoyee = re.sub(r"\bne\s+", " ", p, flags=re.IGNORECASE)
    nettoyee = re.sub(r"\bpas\b", " ", nettoyee, flags=re.IGNORECASE)
    for mod in MODAUX:
        nettoyee = re.sub(rf"\b{mod}\b", " ", nettoyee, flags=re.IGNORECASE)
    nettoyee = re.sub(r"\s+", " ", nettoyee).strip()

    # Recherche du destinataire ("à X")
    destinataire = None
    m_dest = re.split(r"\s+à\s+", nettoyee, maxsplit=1, flags=re.IGNORECASE)
    if len(m_dest) == 2:
        nettoyee, destinataire = m_dest[0].strip(), _nettoyer_gn(m_dest[1])

    # Heuristique positionnelle explicite : GN1 + V + GN2
    tokens = nettoyee.split()
    det_idx = [i for i, t in enumerate(tokens) if t.lower() in DETERMINANTS]
    if len(det_idx) >= 2 and det_idx[0] == 0:
        # ex: Le chien poursuit le chat
        gn1 = _nettoyer_gn(" ".join(tokens[:det_idx[1] - 1]))
        verbe = tokens[det_idx[1] - 1]
        gn2 = _nettoyer_gn(" ".join(tokens[det_idx[1]:]))
        return {
            "statut": "ANALYSE", "sujet": gn1, "verbe": verbe, "objet": gn2,
            "destinataire": destinataire, "negation": negation,
            "modalite": modalite, "cause": cause,
        }
    if len(tokens) >= 3:
        return {
            "statut": "ANALYSE", "sujet": _nettoyer_gn(tokens[0]),
            "verbe": tokens[1], "objet": _nettoyer_gn(" ".join(tokens[2:])),
            "destinataire": destinataire, "negation": negation,
            "modalite": modalite, "cause": cause,
        }
    return {"statut": "NON_RECONNU", "phrase": phrase, "negation": negation, "modalite": modalite, "cause": cause}
