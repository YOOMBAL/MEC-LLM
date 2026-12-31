"""
mec_synthese_v29.py — MEC-LLM V29 : Synthèse multi-documents
==============================================================
Synthétise et compare 3 documents indépendants en conservant les identifiants
de provenance DOC{k}_P{i}_S{j}.
Distingue : points_communs, complementaires, divergences, contradictions,
uniques_par_source, insuffisances.
"""
from __future__ import annotations

from typing import Any


def synthetiser_documents(entrees: list[dict[str, Any]]) -> dict[str, Any]:
    """
    Chaque entrée est un dict :
      {source_id: 'DOC1_P1_S1', doc: 'DOC1', sujet, propriete, negation, modalite, annee?}
    Seuls les FAIT sont comparés pour les contradictions strictes ;
    OPINION/HYPOTHESE sont classés en divergences ou insuffisances.
    """
    par_cle: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for e in entrees:
        par_cle.setdefault((e["sujet"], e["propriete"]), []).append(e)

    points_communs: list[dict[str, Any]] = []
    contradictions: list[dict[str, Any]] = []
    divergences: list[dict[str, Any]] = []
    uniques: list[dict[str, Any]] = []
    complementaires: list[dict[str, Any]] = []

    for (sujet, prop), items in sorted(par_cle.items()):
        docs = sorted({i["doc"] for i in items})
        sources = [i["source_id"] for i in items]
        if len(docs) == 1:
            uniques.append({"sujet": sujet, "propriete": prop, "doc": docs[0], "sources": sources})
            continue

        faits = [i for i in items if i["modalite"] == "FAIT"]
        if len(faits) >= 2:
            negs = {f["negation"] for f in faits}
            if len(negs) == 1:
                points_communs.append({
                    "sujet": sujet, "propriete": prop,
                    "valeur": not next(iter(negs)),
                    "docs": docs, "sources": [f["source_id"] for f in faits],
                })
            else:
                annees = {f.get("annee") for f in faits if f.get("annee") is not None}
                if len(annees) > 1:
                    complementaires.append({
                        "sujet": sujet, "propriete": prop,
                        "type": "evolution_temporelle",
                        "docs": docs, "sources": [f["source_id"] for f in faits],
                    })
                else:
                    contradictions.append({
                        "sujet": sujet, "propriete": prop,
                        "docs": docs, "sources": [f["source_id"] for f in faits],
                    })
        else:
            divergences.append({
                "sujet": sujet, "propriete": prop,
                "reason": "modalite non factuelle (opinion/hypothese)",
                "docs": docs, "sources": sources,
            })

    return {
        "points_communs": points_communs,
        "contradictions": contradictions,
        "divergences": divergences,
        "complementaires": complementaires,
        "uniques_par_source": uniques,
        "nb_sources_total": len(entrees),
    }
