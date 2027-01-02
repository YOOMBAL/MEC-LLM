# -*- coding: utf-8 -*-
"""D5-P100 — induction de règles d'implication entre cadres observés.

Les règles sont des hypothèses descriptives sur des formes partageant des cadres
locaux. TRAIN construit les hypothèses; TEST les évalue sans les modifier.
Aucune étiquette grammaticale ou sémantique n'est utilisée.
"""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path
import sys
import hashlib
import json
from typing import Iterable

_P97 = Path(__file__).resolve().parent.parent / "d5_p97"
_P63 = Path(__file__).resolve().parent.parent / "d5_p63"
for _path in (_P97, _P63):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))
from relations_cadres import _cadre
from induction_cadre_surface import tokeniser_phrase

SCHEMA = "MEC-LLM-D5-P100-1"


class ErreurP100(ValueError):
    pass


def _preparer(phrases: Iterable[str], nom: str) -> tuple[tuple[str, ...], ...]:
    if isinstance(phrases, (str, bytes)):
        raise ErreurP100(nom + "_doit_etre_une_collection_de_phrases")
    try:
        brutes = list(phrases)
    except TypeError as exc:
        raise ErreurP100(nom + "_invalide") from exc
    if not brutes or any(not isinstance(p, str) or not p.strip() for p in brutes):
        raise ErreurP100(nom + "_phrases_non_vides_requises")
    tokens = tuple(sorted(set(tokeniser_phrase(p) for p in brutes)))
    if not tokens or any(not t for t in tokens):
        raise ErreurP100(nom + "_sans_phrase_tokenisable")
    return tokens


def _empreinte(tokens: tuple[tuple[str, ...], ...]) -> str:
    brut = json.dumps(tokens, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(brut.encode("utf-8")).hexdigest()


def _formes_par_cadre(tokens, rayon: int):
    resultat = defaultdict(set)
    for phrase in tokens:
        for pos, forme in enumerate(phrase):
            resultat[_cadre(phrase, pos, rayon)].add(forme)
    return {cadre: set(formes) for cadre, formes in resultat.items()}


def induire_regles(
    phrases_train: Iterable[str], *, rayon: int = 1,
    support_minimal: int = 2, confiance_minimale: float = 0.8,
    gain_minimal: float = 0.1,
) -> dict:
    """Induit A=>B si plusieurs formes de A sont aussi observées dans B."""
    if type(rayon) is not int or not 1 <= rayon <= 3:
        raise ErreurP100("rayon_doit_etre_compris_entre_1_et_3")
    if type(support_minimal) is not int or support_minimal < 2:
        raise ErreurP100("support_minimal_superieur_ou_egal_a_2_requis")
    for nom, valeur in (("confiance_minimale", confiance_minimale),
                        ("gain_minimal", gain_minimal)):
        if isinstance(valeur, bool) or not isinstance(valeur, (int, float)) or not 0 <= valeur <= 1:
            raise ErreurP100(nom + "_doit_etre_dans_0_1")
    train = _preparer(phrases_train, "train")
    par_cadre = _formes_par_cadre(train, rayon)
    univers = set().union(*par_cadre.values())
    regles = []
    cadres = sorted(par_cadre)
    for antecedent in cadres:
        formes_a = par_cadre[antecedent]
        if len(formes_a) < support_minimal:
            continue
        for consequent in cadres:
            if antecedent == consequent:
                continue
            formes_b = par_cadre[consequent]
            temoins = sorted(formes_a & formes_b)
            support = len(temoins)
            confiance = support / len(formes_a)
            base = len(formes_b) / len(univers) if univers else 0.0
            gain = confiance - base
            if support < support_minimal or confiance < confiance_minimale or gain < gain_minimal:
                continue
            regles.append({
                "antecedent": antecedent,
                "consequent": consequent,
                "support": support,
                "formes_antecedent": sorted(formes_a),
                "formes_consequent": sorted(formes_b),
                "temoins_train": temoins,
                "contre_exemples_train": sorted(formes_a - formes_b),
                "confiance_train": round(confiance, 6),
                "taux_base_consequent_train": round(base, 6),
                "gain_sur_base_train": round(gain, 6),
                "statut": "HYPOTHESE_DE_REGLE_NON_VALIDEE",
            })
    regles.sort(key=lambda r: (
        r["antecedent"], -r["confiance_train"], -r["support"], r["consequent"]
    ))
    par_antecedent = defaultdict(list)
    for r in regles:
        par_antecedent[r["antecedent"]].append(r["consequent"])
    for r in regles:
        r["hypotheses_concurrentes_meme_antecedent"] = [
            c for c in par_antecedent[r["antecedent"]] if c != r["consequent"]
        ]
    return {
        "schema": SCHEMA,
        "rayon": rayon,
        "empreinte_train": _empreinte(train),
        "nombre_phrases_train": len(train),
        "parametres": {
            "support_minimal": support_minimal,
            "confiance_minimale": confiance_minimale,
            "gain_minimal": gain_minimal,
        },
        "nombre_regles_candidates": len(regles),
        "regles": regles,
        "test_non_consulte_pendant_induction": True,
        "decision_automatique": None,
        "qualification": "REGLES_D_IMPLICATION_DISTRIBUTIONNELLE_CANDIDATES_NON_GRAMMATICALES",
    }


def evaluer_regles(modele: dict, phrases_test: Iterable[str]) -> dict:
    """Confronte les règles gelées aux formes présentes dans TEST."""
    if not isinstance(modele, dict) or modele.get("schema") != SCHEMA:
        raise ErreurP100("modele_p100_invalide")
    if type(modele.get("rayon")) is not int or not isinstance(modele.get("regles"), list):
        raise ErreurP100("structure_modele_p100_invalide")
    test = _preparer(phrases_test, "test")
    par_cadre = _formes_par_cadre(test, modele["rayon"])
    univers = set().union(*par_cadre.values()) if par_cadre else set()
    details = []
    for regle in modele["regles"]:
        a, b = regle["antecedent"], regle["consequent"]
        formes_a, formes_b = par_cadre.get(a, set()), par_cadre.get(b, set())
        hits, erreurs = sorted(formes_a & formes_b), sorted(formes_a - formes_b)
        base = len(formes_b) / len(univers) if univers else 0.0
        precision = len(hits) / len(formes_a) if formes_a else None
        if not formes_a:
            statut = "NON_EVALUABLE_ANTECEDENT_ABSENT"
        elif not hits:
            statut = "NON_CORROBOREE_DANS_TEST"
        elif erreurs:
            statut = "PARTIELLEMENT_CONTREDITE_DANS_TEST"
        else:
            statut = "CORROBOREE_SANS_CONTRE_EXEMPLE_OBSERVE_DANS_TEST"
        details.append({
            "antecedent": a, "consequent": b,
            "formes_antecedent_test": sorted(formes_a),
            "temoins_test": hits, "contre_exemples_test": erreurs,
            "support_test": len(hits),
            "couverture_antecedent_test": len(formes_a),
            "confiance_test": round(precision, 6) if precision is not None else None,
            "taux_base_consequent_test": round(base, 6),
            "gain_sur_base_test": round(precision - base, 6) if precision is not None else None,
            "statut": statut,
        })
    return {
        "schema": SCHEMA,
        "empreinte_train": modele["empreinte_train"],
        "empreinte_test": _empreinte(test),
        "nombre_phrases_test": len(test),
        "regles_evaluees": len(details),
        "regles_corroborees_sans_contre_exemple": sum(
            d["statut"] == "CORROBOREE_SANS_CONTRE_EXEMPLE_OBSERVE_DANS_TEST" for d in details),
        "regles_partiellement_contredites": sum(
            d["statut"] == "PARTIELLEMENT_CONTREDITE_DANS_TEST" for d in details),
        "details": details,
        "modele_non_modifie": True,
        "test_non_integre_au_modele": True,
        "decision_automatique": None,
        "qualification": "EVALUATION_HORS_ECHANTILLON_SANS_VALIDATION_AUTOMATIQUE",
    }
