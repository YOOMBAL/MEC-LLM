"""
M05 — mec_fidelite_v52.py
Contrôle de fidélité sémantique entre le texte original et la représentation formelle.
"""
from __future__ import annotations

import re


def verifier_fidelite(texte: str, rep: dict) -> dict:
    tl = (texte or "").lower()
    anomalies: list[dict] = []

    # 1. Omission de nombres présents dans le texte (sauf suites sans unité pour PREDIRE)
    nombres_texte = [float(x.replace(",", ".")) if "," in x or "." in x else int(x)
                     for x in re.findall(r"\b\d+(?:[.,]\d+)?\b", tl)]
    nombres_rep = [q["valeur"] for q in rep.get("quantites", [])] + [
        c["valeur"] for c in rep.get("contraintes", []) if isinstance(c.get("valeur"), (int, float))
    ]
    if nombres_texte and not nombres_rep and rep.get("objectif") != "PREDIRE":
        anomalies.append({"type": "OMISSION_QUANTITE", "detail": f"Nombres vus dans le texte mais absents de la représentation : {nombres_texte}"})

    # 2. Perte de négation
    if any(k in tl for k in ("ne ", "n'", "pas ", "aucun", "aucune", "sans ", "interdit")) and not rep.get("negations"):
        anomalies.append({"type": "PERTE_NEGATION", "detail": "Négation présente dans le texte mais non représentée."})

    # 3. Perte d'exception
    if any(k in tl for k in ("sauf", "excepté", "hormis")) and not rep.get("exceptions"):
        anomalies.append({"type": "PERTE_EXCEPTION", "detail": "Exception présente dans le texte mais non représentée."})

    # 4. Vérification de provenance
    if not rep.get("provenance", {}).get("texte_original"):
        anomalies.append({"type": "PROVENANCE_ABSENTE", "detail": "Provenance textuelle manquante."})

    # 5. Incohérence d'unités (ajout injustifié)
    for u in rep.get("unites", []):
        if u != "euro" and u not in tl:
            anomalies.append({"type": "UNITE_AJOUTEE", "detail": f"Unité '{u}' absente du texte original."})

    # 6. Contradiction directe MIN > MAX sur la même unité
    mins: dict[str, float] = {}
    maxs: dict[str, float] = {}
    for c in rep.get("contraintes", []):
        if not isinstance(c.get("valeur"), (int, float)):
            continue
        u = c.get("unite", "")
        if c["type"] in ("MIN", "STRICT_SUP"):
            mins[u] = max(mins.get(u, float("-inf")), c["valeur"])
        if c["type"] in ("MAX", "STRICT_INF"):
            maxs[u] = min(maxs.get(u, float("inf")), c["valeur"])
    for u in set(mins) & set(maxs):
        if mins[u] > maxs[u]:
            anomalies.append({"type": "CONTRADICTION_BORNES", "detail": f"Borne min ({mins[u]}) > borne max ({maxs[u]}) pour l'unité '{u}'."})

    fidele = not any(a["type"] != "CONTRADICTION_BORNES" for a in anomalies)
    return {
        "fidele": fidele,
        "contradictoire": any(a["type"] == "CONTRADICTION_BORNES" for a in anomalies),
        "anomalies": anomalies,
        "statut": "FIDELE" if (fidele and not anomalies) else ("CONTRADICTOIRE" if any(a["type"] == "CONTRADICTION_BORNES" for a in anomalies) else "NON_FIDELE"),
    }
