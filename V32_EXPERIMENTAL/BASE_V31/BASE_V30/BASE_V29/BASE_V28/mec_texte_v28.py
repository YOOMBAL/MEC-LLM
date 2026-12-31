"""
mec_texte_v28.py — MEC-LLM V28, Axe A : Segmentation et représentation
======================================================================
Découpe un document en paragraphes et phrases avec identifiants stables
(DOC_P{i}_S{j}) et positions exactes dans le texte source original.
Ne modifie jamais silencieusement le texte source.
"""
from __future__ import annotations

import re
from typing import Any


def segmenter_document(doc_id: str, texte: str) -> dict[str, Any]:
    """Segmente un texte en paragraphes puis en phrases avec offsets exacts."""
    paragraphes_bruts = [m for m in re.finditer(r"[^\n]+(?:\n(?!\s*\n)[^\n]+)*", texte)]
    paragraphes: list[dict[str, Any]] = []
    toutes_phrases: list[dict[str, Any]] = []

    for idx_p, m_p in enumerate(paragraphes_bruts, start=1):
        p_id = f"{doc_id}_P{idx_p}"
        p_texte = m_p.group(0)
        p_debut = m_p.start()

        phrases_p: list[dict[str, Any]] = []
        for idx_s, m_s in enumerate(re.finditer(r"[^.!?]+[.!?]?", p_texte), start=1):
            s_brute = m_s.group(0)
            s_net = s_brute.strip()
            if not s_net:
                continue
            decalage_gauche = len(s_brute) - len(s_brute.lstrip())
            debut = p_debut + m_s.start() + decalage_gauche
            fin = debut + len(s_net)
            s_id = f"{p_id}_S{len(phrases_p) + 1}"
            obj_s = {
                "id": s_id,
                "doc_id": doc_id,
                "paragraphe_id": p_id,
                "texte": s_net,
                "debut": debut,
                "fin": fin,
            }
            phrases_p.append(obj_s)
            toutes_phrases.append(obj_s)

        paragraphes.append({
            "id": p_id,
            "texte": p_texte.strip(),
            "debut": p_debut,
            "fin": m_p.end(),
            "phrases": phrases_p,
        })

    return {
        "doc_id": doc_id,
        "texte_original": texte,
        "nb_paragraphes": len(paragraphes),
        "nb_phrases": len(toutes_phrases),
        "paragraphes": paragraphes,
        "phrases": toutes_phrases,
    }
