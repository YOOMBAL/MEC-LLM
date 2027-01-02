# -*- coding: utf-8 -*-
"""D5-P86 — confrontation de concepts candidats avec des contextes inédits.

P86 n'attribue aucune signification. Il mesure si les rapprochements
distributionnels de P83 réapparaissent dans un corpus d'évaluation distinct.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
from typing import Any, Iterable, Mapping

_D5_DIR = Path(__file__).resolve().parent.parent
_P63_DIR = str(_D5_DIR / "d5_p63")
if _P63_DIR not in sys.path:
    sys.path.insert(0, _P63_DIR)
from induction_cadre_surface import tokeniser_phrase

SCHEMA_P86 = "MEC-LLM-D5-P86-1"


class ErreurConfrontation(ValueError):
    pass


def _jaccard(a: set[str], b: set[str]) -> float:
    union = a | b
    return len(a & b) / len(union) if union else 0.0


def _profils(phrases: list[str]) -> tuple[dict[str, set[str]], dict[str, int]]:
    profils: dict[str, set[str]] = {}
    support: dict[str, int] = {}
    for phrase in phrases:
        tokens = tokeniser_phrase(phrase)
        if not tokens:
            continue
        for forme in set(tokens):
            support[forme] = support.get(forme, 0) + 1
        for i, forme in enumerate(tokens):
            gauche = tokens[i - 1] if i else "<DEBUT>"
            droite = tokens[i + 1] if i + 1 < len(tokens) else "<FIN>"
            profils.setdefault(forme, set()).update(
                {"GAUCHE:" + gauche, "DROITE:" + droite}
            )
    return profils, support


def confronter_concepts(
    rapport_p83: Mapping[str, Any],
    phrases_evaluation: Iterable[str],
    *,
    support_minimal: int = 2,
    similarite_minimale: float = 0.20,
    tolerance_baisse: float = 0.35,
) -> dict:
    """Confronte les paires P83 à un corpus distinct fourni par l'appelant."""
    if not isinstance(rapport_p83, Mapping) or rapport_p83.get("schema") != "MEC-LLM-D5-P83-1":
        raise ErreurConfrontation("rapport_p83_invalide")
    if type(support_minimal) is not int or support_minimal < 1:
        raise ErreurConfrontation("support_minimal_invalide")
    for nom, valeur in (("similarite_minimale", similarite_minimale),
                        ("tolerance_baisse", tolerance_baisse)):
        if isinstance(valeur, bool) or not isinstance(valeur, (int, float)) or not 0 <= valeur <= 1:
            raise ErreurConfrontation(nom + "_invalide")
    phrases = list(phrases_evaluation)
    if len(phrases) < 2 or any(not isinstance(p, str) or not p.strip() for p in phrases):
        raise ErreurConfrontation("corpus_evaluation_insuffisant_ou_invalide")
    normalisees = [" ".join(tokeniser_phrase(p)) for p in phrases]
    if len(set(normalisees)) != len(normalisees):
        raise ErreurConfrontation("phrases_evaluation_dupliquees")
    empreinte_eval = hashlib.sha256("\n".join(sorted(normalisees)).encode("utf-8")).hexdigest()
    empreinte_train = rapport_p83.get("empreinte_train")
    if empreinte_eval == empreinte_train:
        raise ErreurConfrontation("empreinte_train_test_identique")

    concepts = rapport_p83.get("concepts")
    if not isinstance(concepts, list):
        raise ErreurConfrontation("concepts_absents")
    profils, supports = _profils(phrases)
    resultats = []
    for concept in concepts:
        if not isinstance(concept, Mapping):
            raise ErreurConfrontation("concept_invalide")
        cid, formes = concept.get("identifiant"), concept.get("formes")
        preuves = concept.get("paires_evidence")
        if (not isinstance(cid, str) or not cid or not isinstance(formes, list)
                or len(formes) < 2 or not isinstance(preuves, list)):
            raise ErreurConfrontation("structure_concept_invalide")
        index_preuves = {}
        for preuve in preuves:
            if not isinstance(preuve, Mapping):
                raise ErreurConfrontation("preuve_invalide")
            a, b, score = preuve.get("forme_a"), preuve.get("forme_b"), preuve.get("similarite_jaccard")
            if a not in formes or b not in formes or a == b:
                raise ErreurConfrontation("paire_hors_concept")
            if isinstance(score, bool) or not isinstance(score, (int, float)) or not 0 <= score <= 1:
                raise ErreurConfrontation("score_train_invalide")
            key = tuple(sorted((a, b)))
            if key in index_preuves:
                raise ErreurConfrontation("paire_dupliquee")
            index_preuves[key] = float(score)
        attendues = {tuple(sorted((a, b))) for i, a in enumerate(formes) for b in formes[i + 1:]}
        if set(index_preuves) != attendues:
            raise ErreurConfrontation("preuves_internes_incompletes")

        paires_eval = []
        for a, b in sorted(attendues):
            if a not in profils or b not in profils:
                score_eval = None
                communs = []
            else:
                communs = sorted(profils[a] & profils[b])
                score_eval = _jaccard(profils[a], profils[b])
            score_train = index_preuves[(a, b)]
            baisse = None if score_eval is None else max(0.0, score_train - score_eval)
            support_a, support_b = supports.get(a, 0), supports.get(b, 0)
            suffisants = support_a >= support_minimal and support_b >= support_minimal
            paires_eval.append({
                "forme_a": a, "forme_b": b,
                "support_a": support_a, "support_b": support_b,
                "similarite_train": score_train, "similarite_evaluation": score_eval,
                "baisse_similarity": baisse, "contextes_communs_evaluation": communs,
                "evaluable": suffisants and score_eval is not None,
            })
        evaluables = [p for p in paires_eval if p["evaluable"]]
        if len(evaluables) != len(paires_eval):
            statut = "DONNEES_INSUFFISANTES"
        elif any(p["similarite_evaluation"] < similarite_minimale
                 or p["baisse_similarity"] > tolerance_baisse for p in evaluables):
            statut = "FRAGILITE_OU_DIVERGENCE_OBSERVEE"
        else:
            statut = "TRANSFERT_DISTRIBUTIONNEL_CORROBORE"
        resultats.append({
            "concept_id": cid, "statut_confrontation": statut,
            "nombre_paires": len(paires_eval), "nombre_paires_evaluables": len(evaluables),
            "paires": paires_eval,
            "interpretation_semantique": None,
        })
    return {
        "schema": SCHEMA_P86, "empreinte_train": empreinte_train,
        "empreinte_evaluation": empreinte_eval,
        "nombre_phrases_evaluation": len(phrases),
        "concepts": resultats,
        "limite": "Une stabilité distributionnelle ne démontre ni sens commun, ni catégorie grammaticale, ni vérité linguistique.",
    }
