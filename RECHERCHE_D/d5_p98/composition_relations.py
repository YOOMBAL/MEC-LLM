# -*- coding: utf-8 -*-
"""D5-P98 — test falsifiable de composition de relations de cadres."""
from __future__ import annotations
from collections import defaultdict
import hashlib, json
from pathlib import Path
import sys
from typing import Iterable

_P97 = Path(__file__).resolve().parent.parent / "d5_p97"
if str(_P97) not in sys.path:
    sys.path.insert(0, str(_P97))
from relations_cadres import _cadre
from induction_cadre_surface import tokeniser_phrase

SCHEMA = "MEC-LLM-D5-P98-1"

class ErreurP98(ValueError):
    pass

def _empreinte(tokenisees):
    brut = json.dumps(tokenisees, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(brut.encode("utf-8")).hexdigest()

def _preparer(phrases: Iterable[str], nom: str):
    brutes = list(phrases)
    if not brutes or any(not isinstance(p, str) or not p.strip() for p in brutes):
        raise ErreurP98(nom + "_doit_contenir_des_phrases_non_vides")
    resultat = tuple(sorted(set(tokeniser_phrase(p) for p in brutes)))
    if not resultat:
        raise ErreurP98(nom + "_sans_phrase_tokenisable")
    return resultat

def apprendre_relations(phrases_train: Iterable[str], *, rayon: int = 1,
                        cadres_communs_minimaux: int = 1) -> dict:
    """Apprend des arêtes de co-occupation sans interprétation linguistique."""
    if type(rayon) is not int or not 1 <= rayon <= 3:
        raise ErreurP98("rayon_doit_etre_compris_entre_1_et_3")
    if type(cadres_communs_minimaux) is not int or cadres_communs_minimaux < 1:
        raise ErreurP98("seuil_de_cadres_invalide")
    train = _preparer(phrases_train, "train")
    # cadre -> forme -> indices des phrases distinctes
    observations = defaultdict(lambda: defaultdict(set))
    for no, tokens in enumerate(train):
        for pos, forme in enumerate(tokens):
            observations[_cadre(tokens, pos, rayon)][forme].add(no)
    par_forme = defaultdict(set)
    for cadre, formes in observations.items():
        if len(formes) >= 2:
            for forme in formes:
                par_forme[forme].add(cadre)
    formes = sorted(par_forme)
    aretes = []
    for i, a in enumerate(formes):
        for b in formes[i + 1:]:
            communs = sorted(par_forme[a] & par_forme[b])
            if len(communs) < cadres_communs_minimaux:
                continue
            phrases_temoin = set()
            for cadre in communs:
                for forme in (a, b):
                    phrases_temoin.update(observations[cadre][forme])
            aretes.append({
                "a": a, "b": b, "cadres_temoins": communs,
                "phrases_temoins": sorted(phrases_temoin),
                "support_phrases": len(phrases_temoin),
            })
    return {
        "schema": SCHEMA, "rayon": rayon,
        "empreinte_train": _empreinte(train),
        "nombre_phrases_train": len(train), "aretes": aretes,
        "statut": "COOCCUPATIONS_OBSERVEES_NON_INTERPRETEES",
    }

def composer_hypotheses(modele: dict) -> list[dict]:
    """Compose deux arêtes indépendantes en hypothèse A-C non validée."""
    if not isinstance(modele, dict) or modele.get("schema") != SCHEMA:
        raise ErreurP98("modele_p98_invalide")
    aretes = modele.get("aretes")
    if not isinstance(aretes, list):
        raise ErreurP98("aretes_invalides")
    adj = defaultdict(list)
    for e in aretes:
        if not isinstance(e, dict) or not all(k in e for k in
                ("a", "b", "cadres_temoins", "phrases_temoins")):
            raise ErreurP98("arete_mal_formee")
        adj[e["a"]].append(e)
        adj[e["b"]].append(e)
    hypotheses, vus = [], set()
    for pivot, incidents in adj.items():
        for gauche in incidents:
            a = gauche["b"] if gauche["a"] == pivot else gauche["a"]
            for droite in incidents:
                if gauche is droite:
                    continue
                c = droite["b"] if droite["a"] == pivot else droite["a"]
                if a == c:
                    continue
                cadres_g, cadres_d = set(gauche["cadres_temoins"]), set(droite["cadres_temoins"])
                phrases_g, phrases_d = set(gauche["phrases_temoins"]), set(droite["phrases_temoins"])
                # Indépendance opérationnelle : cadres ET phrases disjoints.
                if cadres_g & cadres_d or phrases_g & phrases_d:
                    continue
                paire = tuple(sorted((a, c)))
                cle = (paire, pivot, tuple(sorted(cadres_g)), tuple(sorted(cadres_d)))
                if cle in vus:
                    continue
                vus.add(cle)
                hypotheses.append({
                    "forme_a": paire[0], "pivot": pivot, "forme_c": paire[1],
                    "arete_ab": {"cadres": sorted(cadres_g), "phrases": sorted(phrases_g)},
                    "arete_bc": {"cadres": sorted(cadres_d), "phrases": sorted(phrases_d)},
                    "independance_temoin": True,
                    "prediction": "COOCCUPATION_DIRECTE_A_C_DANS_UN_CADRE_TEST",
                    "statut": "HYPOTHESE_COMPOSITION_NON_VALIDEE",
                })
    return sorted(hypotheses, key=lambda h: (
        h["forme_a"], h["pivot"], h["forme_c"],
        json.dumps(h["arete_ab"], sort_keys=True),
        json.dumps(h["arete_bc"], sort_keys=True)))

def evaluer_hypotheses(modele: dict, hypotheses: list[dict],
                       phrases_test: Iterable[str]) -> dict:
    """Évalue A-C dans TEST sans réapprendre ni modifier TRAIN."""
    if not isinstance(modele, dict) or modele.get("schema") != SCHEMA:
        raise ErreurP98("modele_p98_invalide")
    if not isinstance(hypotheses, list):
        raise ErreurP98("hypotheses_invalides")
    test = _preparer(phrases_test, "test")
    cadres = defaultdict(set)
    for tokens in test:
        for pos, forme in enumerate(tokens):
            cadres[_cadre(tokens, pos, modele["rayon"])].add(forme)
    details = []
    for h in hypotheses:
        a, c = h["forme_a"], h["forme_c"]
        temoins = sorted(cadre for cadre, formes in cadres.items()
                         if a in formes and c in formes)
        details.append({
            "forme_a": a, "pivot": h["pivot"], "forme_c": c,
            "temoins_directs_test": temoins,
            "prediction_observee": bool(temoins),
            "statut": ("PREDICTION_CORROBOREE_DANS_TEST" if temoins
                       else "PREDICTION_NON_CORROBOREE_DANS_TEST"),
        })
    return {
        "schema": SCHEMA, "empreinte_test": _empreinte(test),
        "nombre_phrases_test": len(test), "hypotheses_evaluees": len(details),
        "predictions_corroborees": sum(d["prediction_observee"] for d in details),
        "details": details, "test_non_integre_au_modele": True,
        "decision_automatique": None,
        "qualification": "TEST_DE_COMPOSITION_FALSIFIABLE_SANS_TRANSITIVITE_POSTULEE",
    }
