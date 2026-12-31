"""
M08 — mec_comprehension_multidocuments_v55.py
Comparaison multi-documents : informations communes, complémentaires et divergences.
"""
from __future__ import annotations

from mec_contradictions_documentaires_v55 import detecter_contradictions


def comparer_documents(connaissances: list[dict]) -> dict:
    par_cle: dict[str, set] = {}
    sources_par_cle: dict[str, set] = {}
    for k in connaissances:
        c = k.get("cle")
        if not c:
            continue
        par_cle.setdefault(c, set()).add(str(k.get("valeur")))
        sources_par_cle.setdefault(c, set()).add(k.get("doc_id"))

    communes = [c for c, vals in par_cle.items() if len(vals) == 1 and len(sources_par_cle[c]) > 1]
    complementaires = [c for c, srcs in sources_par_cle.items() if len(srcs) == 1]
    divergences = detecter_contradictions(connaissances)
    return {
        "communes": sorted(communes),
        "complementaires": sorted(complementaires),
        "divergences": divergences,
    }
