"""
M07 — mec_resolution_v52.py
Résolution déterministe et planification à partir d'un problème construit.
Réutilise la logique de résolution sur espace discret / contraintes.
"""
from __future__ import annotations

import os
import sys

DOSSIER = os.path.dirname(os.path.abspath(__file__))
BASE_V51 = os.path.join(DOSSIER, "BASE_V51")
if BASE_V51 not in sys.path:
    sys.path.insert(0, BASE_V51)

try:
    from mec_modeles_v51 import appliquer_induction_v50  # noqa: E402
except Exception:
    appliquer_induction_v50 = None


def resoudre_probleme(probleme: dict, texte_original: str = "") -> dict:
    if not probleme.get("exploitable", False):
        return {
            "statut": "NON_RESOLU",
            "motif": probleme.get("raison", "NON_EXPLOITABLE"),
            "resultat": None,
            "etapes": [],
            "unites": probleme.get("unites", []),
        }

    obj = probleme["objectif"]
    quantites = probleme.get("donnees_fournies", [])
    contraintes = probleme.get("contraintes", [])
    tl = (texte_original or "").lower()
    etapes: list[str] = []

    # Détection de contradiction de bornes
    mins: dict[str, float] = {}
    maxs: dict[str, float] = {}
    for c in contraintes:
        if not isinstance(c.get("valeur"), (int, float)):
            continue
        u = c.get("unite", "")
        if c["type"] in ("MIN", "STRICT_SUP"):
            mins[u] = max(mins.get(u, float("-inf")), c["valeur"])
        if c["type"] in ("MAX", "STRICT_INF"):
            maxs[u] = min(maxs.get(u, float("inf")), c["valeur"])
    for u in set(mins) & set(maxs):
        if mins[u] > maxs[u]:
            return {
                "statut": "CONTRADICTOIRE",
                "motif": f"Contradiction entre min={mins[u]} et max={maxs[u]} ({u or 'sans unité'})",
                "resultat": None,
                "etapes": ["Vérification des bornes de contraintes : contradiction détectée."],
                "unites": [u] if u else [],
            }

    if obj == "CALCULER":
        if not quantites:
            return {
                "statut": "SOUS_DETERMINE",
                "motif": "Aucune quantité numérique fournie pour le calcul.",
                "resultat": None,
                "etapes": [],
                "unites": [],
            }
        # Homogénéité d'unités
        unites = {q["unite"] for q in quantites}
        if len(unites) > 1:
            return {
                "statut": "AMBIGU_UNITES",
                "motif": f"Unités hétérogènes sans règle de conversion explicite : {sorted(unites)}",
                "resultat": None,
                "etapes": ["Détection d'unités multiples."],
                "unites": sorted(unites),
            }
        vals = [q["valeur"] for q in quantites]
        u = next(iter(unites))
        if any(k in tl for k in ("reste", "différence", "difference", "dépense", "depense", "enlève", "enleve", "retire", "moins ")):
            res = vals[0] - sum(vals[1:])
            etapes.append(f"Soustraction : {vals[0]} - {sum(vals[1:])} = {res} {u}")
        else:
            res = sum(vals)
            etapes.append(f"Addition : {' + '.join(str(v) for v in vals)} = {res} {u}")
        return {
            "statut": "RESOLU",
            "motif": "OK",
            "resultat": res,
            "unite": u,
            "etapes": etapes,
            "unites": [u],
        }

    if obj == "VERIFIER":
        if not quantites or not contraintes:
            return {
                "statut": "SOUS_DETERMINE",
                "motif": "Données ou contraintes insuffisantes pour vérifier.",
                "resultat": None,
                "etapes": [],
                "unites": probleme.get("unites", []),
            }
        val = quantites[0]["valeur"]
        u = quantites[0]["unite"]
        respecte = True
        for c in contraintes:
            if not isinstance(c.get("valeur"), (int, float)):
                continue
            cv = c["valeur"]
            if c["type"] == "MIN" and not (val >= cv):
                respecte = False
            elif c["type"] == "MAX" and not (val <= cv):
                respecte = False
            elif c["type"] == "STRICT_SUP" and not (val > cv):
                respecte = False
            elif c["type"] == "STRICT_INF" and not (val < cv):
                respecte = False
            etapes.append(f"Vérification {c['type']} {cv} sur {val} : {'OK' if respecte else 'ECHEC'}")
        return {
            "statut": "RESOLU",
            "motif": "OK",
            "resultat": respecte,
            "unite": u,
            "etapes": etapes,
            "unites": [u],
        }

    if obj == "CONTRADICTION":
        return {
            "statut": "RESOLU",
            "motif": "AUCUNE_CONTRADICTION_DETECTEE",
            "resultat": False,
            "etapes": ["Vérification des bornes : aucune contradiction numérique détectée."],
            "unites": probleme.get("unites", []),
        }

    if obj == "PLANIFIER":
        ordres = [c["valeur"] for c in contraintes if c["type"] == "ORDRE"]
        if not ordres:
            return {
                "statut": "SOUS_DETERMINE",
                "motif": "Aucune relation d'ordre extraite.",
                "resultat": None,
                "etapes": [],
                "unites": [],
            }
        return {
            "statut": "RESOLU",
            "motif": "OK",
            "resultat": ordres,
            "etapes": [f"Ordres extraits : {ordres}"],
            "unites": [],
        }

    if obj == "PREDIRE" and appliquer_induction_v50 is not None:
        import re
        nums = [int(x) for x in re.findall(r"-?\d+", texte_original or "")]
        if len(nums) >= 3:
            ind = appliquer_induction_v50(nums)
            return {
                "statut": "RESOLU",
                "motif": "OK",
                "resultat": ind.get("prediction"),
                "etapes": [f"Induction V50 : {ind}"],
                "unites": [],
            }

    return {
        "statut": "SOUS_DETERMINE",
        "motif": f"Objectif '{obj}' non résolu automatiquement sans précision supplémentaire.",
        "resultat": None,
        "etapes": [],
        "unites": probleme.get("unites", []),
    }
