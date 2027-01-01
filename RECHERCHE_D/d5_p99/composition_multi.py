# -*- coding: utf-8 -*-
"""D5-P99 — généralisation par chemins multi-relations, avec témoins disjoints.

Une chaîne de relations de co-occupation n'implique pas la relation entre ses
extrémités. Le module formule des prédictions inédites et les confronte à TEST.
Aucune interprétation grammaticale ou sémantique n'est attribuée.
"""
from __future__ import annotations
from collections import defaultdict
from typing import Iterable
import hashlib
import json
from pathlib import Path
import sys

_P98 = Path(__file__).resolve().parent.parent / "d5_p98"
_P97 = Path(__file__).resolve().parent.parent / "d5_p97"
for _p in (_98 := _P98, _P97):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
from composition_relations import SCHEMA as SCHEMA_P98
from composition_relations import ErreurP98, _preparer, _empreinte
from relations_cadres import _cadre

SCHEMA = "MEC-LLM-D5-P99-1"


class ErreurP99(ValueError):
    pass


def composer_chemins(modele: dict, *, longueur_max: int = 4) -> dict:
    """Énumère les chemins simples inédits, témoins pairwise disjoints."""
    if not isinstance(modele, dict) or modele.get("schema") != SCHEMA_P98:
        raise ErreurP99("modele_p98_requis")
    if type(longueur_max) is not int or not 2 <= longueur_max <= 5:
        raise ErreurP99("longueur_max_doit_etre_comprise_entre_2_et_5")
    aretes = modele.get("aretes")
    if not isinstance(aretes, list):
        raise ErreurP99("aretes_invalides")
    adj = defaultdict(list)
    directes = set()
    for e in aretes:
        if not isinstance(e, dict) or not all(
            k in e for k in ("a", "b", "cadres_temoins", "phrases_temoins")
        ):
            raise ErreurP99("arete_mal_formee")
        a, b = e["a"], e["b"]
        if not isinstance(a, str) or not isinstance(b, str) or a == b:
            raise ErreurP99("formes_arete_invalides")
        directes.add(frozenset((a, b)))
        adj[a].append((b, e))
        adj[b].append((a, e))

    hypotheses = {}
    def explorer(depart, courant, noeuds, cadres_utilises, phrases_utilisees, chemins):
        if len(chemins) >= 2:
            cle_directe = frozenset((depart, courant))
            if cle_directe not in directes:
                cle = (min(depart, courant), max(depart, courant), tuple(noeuds))
                hypotheses.setdefault(cle, {
                    "forme_depart": depart,
                    "formes_intermediaires": list(noeuds[1:-1]),
                    "forme_arrivee": courant,
                    "longueur": len(chemins),
                    "aretes": chemins,
                    "cadres_temoins_disjoints": True,
                    "phrases_temoins_disjointes": True,
                    "statut": "HYPOTHESE_MULTI_RELATION_NON_VALIDEE",
                })
        if len(chemins) >= longueur_max:
            return
        for suivant, arete in sorted(adj[courant], key=lambda x: x[0]):
            if suivant in noeuds:
                continue
            cs, ps = set(arete["cadres_temoins"]), set(arete["phrases_temoins"])
            if cs & cadres_utilises or ps & phrases_utilisees:
                continue
            trace = {
                "a": arete["a"], "b": arete["b"],
                "cadres": sorted(cs), "phrases": sorted(ps),
            }
            explorer(depart, suivant, noeuds + [suivant],
                     cadres_utilises | cs, phrases_utilisees | ps,
                     chemins + [trace])

    for depart in sorted(adj):
        explorer(depart, depart, [depart], set(), set(), [])
    resultat = sorted(hypotheses.values(), key=lambda h: (
        h["longueur"], h["forme_depart"], h["forme_arrivee"],
        tuple(h["formes_intermediaires"])))
    return {
        "schema": SCHEMA,
        "empreinte_train": modele.get("empreinte_train"),
        "longueur_max": longueur_max,
        "nombre_hypotheses": len(resultat),
        "hypotheses": resultat,
        "regle": "CHEMINS_SIMPLES_TEMOINS_PAIRWISE_DISJOINTS_EXTREMITES_NON_DIRECTES",
        "decision_automatique": None,
    }


def evaluer_chemins(modele: dict, hypotheses: dict,
                    phrases_test: Iterable[str]) -> dict:
    """Teste seulement la co-occupation directe des extrémités dans TEST."""
    if not isinstance(modele, dict) or modele.get("schema") != SCHEMA_P98:
        raise ErreurP99("modele_p98_requis")
    if not isinstance(hypotheses, dict) or hypotheses.get("schema") != SCHEMA:
        raise ErreurP99("hypotheses_p99_invalides")
    if hypotheses.get("empreinte_train") != modele.get("empreinte_train"):
        raise ErreurP99("empreinte_train_incompatible")
    try:
        test = _preparer(phrases_test, "test")
    except ErreurP98 as exc:
        raise ErreurP99(str(exc)) from exc
    cadres = defaultdict(set)
    for tokens in test:
        for pos, forme in enumerate(tokens):
            cadres[_cadre(tokens, pos, modele["rayon"])].add(forme)
    details = []
    for h in hypotheses["hypotheses"]:
        a, b = h["forme_depart"], h["forme_arrivee"]
        temoins = sorted(c for c, formes in cadres.items() if a in formes and b in formes)
        details.append({
            "chemin": [a] + h["formes_intermediaires"] + [b],
            "longueur": h["longueur"],
            "temoins_directs_test": temoins,
            "prediction_observee": bool(temoins),
            "statut": "PREDICTION_CORROBOREE_DANS_TEST" if temoins
                      else "PREDICTION_NON_CORROBOREE_DANS_TEST",
        })
    return {
        "schema": SCHEMA,
        "empreinte_test": _empreinte(test),
        "nombre_phrases_test": len(test),
        "hypotheses_evaluees": len(details),
        "predictions_corroborees": sum(d["prediction_observee"] for d in details),
        "details": details,
        "test_non_integre_au_modele": True,
        "modele_non_modifie": True,
        "decision_automatique": None,
        "qualification": "GENERALISATION_MULTI_CHEMINS_A_EVALUER_SANS_TRANSITIVITE",
    }
