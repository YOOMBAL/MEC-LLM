"""
mec_comprehension_v26.py — MEC-LLM V26, Expérience B (Compréhension structurée)
================================================================================
Analyse des phrases simples en français pour extraire séparément :
  sujet, verbe, objet, propriete, negation, relation, condition, inconnu.

Ne confond pas extraction grammaticale, compréhension sémantique et raisonnement
logique. Les résultats sont évalués contre une référence indépendante.
"""
from __future__ import annotations

import re
from typing import Any


def analyser_phrase_fr(phrase: str) -> dict[str, Any]:
    """Extracteur déterministe basé sur motifs grammaticaux français."""
    brute = phrase.strip()
    p = brute.rstrip(".!?").strip()
    p_min = p.lower()

    res: dict[str, Any] = {
        "phrase": brute,
        "sujet": None,
        "verbe": None,
        "objet": None,
        "propriete": None,
        "negation": False,
        "relation": None,
        "condition": None,
        "quantificateur": None,
        "inconnu": False,
    }

    # Conditionnelle : "Si X alors Y"
    m_si = re.match(r"^si\s+(.+?),\s*alors\s+(.+)$", p_min)
    if not m_si:
        m_si = re.match(r"^si\s+(.+?)\s+alors\s+(.+)$", p_min)
    if m_si:
        res["condition"] = m_si.group(1).strip()
        sous = analyser_phrase_fr(m_si.group(2).strip())
        res["sujet"] = sous["sujet"]
        res["verbe"] = sous["verbe"]
        res["objet"] = sous["objet"]
        res["propriete"] = sous["propriete"]
        res["negation"] = sous["negation"]
        res["relation"] = "implication"
        return res

    # Quantificateur universel : "Tous les X ..." / "Tout X ..."
    m_q = re.match(r"^(tous les|toutes les|tout|toute|aucun|aucune|certains|certaines)\s+(.+)$", p_min)
    if m_q:
        res["quantificateur"] = m_q.group(1)
        if m_q.group(1) in ("aucun", "aucune"):
            res["negation"] = True
        p_min = m_q.group(2).strip()

    # Cause / conséquence : "X provoque Y" / "X cause Y" / "X entraine Y"
    m_cause = re.match(r"^(.+?)\s+(provoque|cause|entraîne|entraine)\s+(?:de la |du |des |la |le |l'|les |un |une )?(.+)$", p_min)
    if m_cause:
        res["sujet"] = _nettoyer_gn(m_cause.group(1))
        res["verbe"] = m_cause.group(2)
        res["objet"] = _nettoyer_gn(m_cause.group(3))
        res["relation"] = "cause"
        return res

    # Négation + possession : "X ne possède pas Y" / "X n'a pas Y"
    m_neg_pos = re.match(r"^(.+?)\s+(?:ne possède pas|ne possede pas|n'a pas|ne peut pas|ne sait pas)\s+(?:de |d'|la |le |l'|les |un |une )?(.+)$", p_min)
    if m_neg_pos:
        res["sujet"] = _nettoyer_gn(m_neg_pos.group(1))
        res["verbe"] = "ne_possede_pas"
        res["objet"] = _nettoyer_gn(m_neg_pos.group(2))
        res["propriete"] = res["objet"]
        res["negation"] = True
        res["relation"] = "ne_possede_pas_propriete"
        return res

    # Négation + identité / appartenance : "X n'est pas un Y" / "X n'est pas Y"
    m_neg_est = re.match(r"^(.+?)\s+n'est pas\s+(?:un |une |le |la |l'|les )?(.+)$", p_min)
    if m_neg_est:
        res["sujet"] = _nettoyer_gn(m_neg_est.group(1))
        res["verbe"] = "n'est pas"
        res["objet"] = _nettoyer_gn(m_neg_est.group(2))
        res["negation"] = True
        res["relation"] = "est_différent_de"
        return res

    # Possession positive : "X possède Y" / "X possèdent Y" / "X a Y"
    m_pos = re.match(r"^(.+?)\s+(possède|possede|possèdent|possedent|a|ont)\s+(?:des |de la |du |la |le |l'|les |un |une )?(.+)$", p_min)
    if m_pos:
        res["sujet"] = _nettoyer_gn(m_pos.group(1))
        res["verbe"] = m_pos.group(2)
        res["objet"] = _nettoyer_gn(m_pos.group(3))
        res["propriete"] = res["objet"]
        res["relation"] = "possede_propriete"
        return res

    # Appartenance : "X est un Y" / "X est une Y"
    m_est_un = re.match(r"^(.+?)\s+(?:est un|est une|sont des)\s+(.+)$", p_min)
    if m_est_un:
        res["sujet"] = _nettoyer_gn(m_est_un.group(1))
        res["verbe"] = "est_un"
        res["objet"] = _nettoyer_gn(m_est_un.group(2))
        res["relation"] = "est_un"
        return res

    # Identité : "X est identique à Y" / "X signifie Y"
    m_id = re.match(r"^(.+?)\s+(?:est identique à|est identique a|équivaut à|equivaut a|signifie)\s+(.+)$", p_min)
    if m_id:
        res["sujet"] = _nettoyer_gn(m_id.group(1))
        res["verbe"] = "est_identique_à"
        res["objet"] = _nettoyer_gn(m_id.group(2))
        res["relation"] = "est_identique_à"
        return res

    # Phrase non reconnue -> inconnu explicite
    res["inconnu"] = True
    return res


def _nettoyer_gn(texte: str) -> str:
    t = texte.strip()
    t = re.sub(r"^(le |la |les |l'|un |une |des )", "", t)
    return t.strip()
