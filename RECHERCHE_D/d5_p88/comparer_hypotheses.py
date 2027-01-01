# -*- coding: utf-8 -*-
"""D5-P88 — confrontation prudente d'hypothèses concurrentes issues de P87.

P88 compare des hypothèses sur le même jeu d'évaluation et les mêmes paires.
Il ne choisit jamais une explication sémantique et ne valide aucune connaissance.
"""
from __future__ import annotations

from typing import Any, Mapping, Iterable
import hashlib
import json


SCHEMA_P87 = "MEC-LLM-D5-P87-1"
SCHEMA_P88 = "MEC-LLM-D5-P88-1"


class ErreurComparaisonHypotheses(ValueError):
    """Entrée concurrente incompatible ou insuffisante."""


def _empreinte_objet(objet: Any) -> str:
    brut = json.dumps(objet, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(brut.encode("utf-8")).hexdigest()


def _extraire_hypothese(entree: Mapping[str, Any]) -> dict:
    identifiant = entree.get("hypothese_id")
    rapport = entree.get("rapport_p87")
    if not isinstance(identifiant, str) or not identifiant.strip():
        raise ErreurComparaisonHypotheses("identifiant_hypothese_absent")
    if not isinstance(rapport, Mapping) or rapport.get("schema") != SCHEMA_P87:
        raise ErreurComparaisonHypotheses("rapport_p87_invalide")
    empreinte = rapport.get("empreinte_evaluation")
    concepts = rapport.get("concepts")
    if not isinstance(empreinte, str) or len(empreinte) != 64:
        raise ErreurComparaisonHypotheses("empreinte_evaluation_invalide")
    if not isinstance(concepts, list) or len(concepts) != 1:
        raise ErreurComparaisonHypotheses("un_seul_concept_par_hypothese_requis")
    concept = concepts[0]
    if not isinstance(concept, Mapping):
        raise ErreurComparaisonHypotheses("concept_invalide")
    paires = concept.get("paires")
    if not isinstance(paires, list) or not paires:
        raise ErreurComparaisonHypotheses("paires_absentes")
    scores = {}
    for paire in paires:
        if not isinstance(paire, Mapping):
            raise ErreurComparaisonHypotheses("paire_invalide")
        a, b = paire.get("forme_a"), paire.get("forme_b")
        if not isinstance(a, str) or not a or not isinstance(b, str) or not b or a == b:
            raise ErreurComparaisonHypotheses("formes_paire_invalides")
        cle = tuple(sorted((a, b)))
        if cle in scores:
            raise ErreurComparaisonHypotheses("paire_dupliquee")
        support = paire.get("support_documents_independants")
        effet = paire.get("ecart_observe_moins_nul")
        depasse = paire.get("depasse_controle_95")
        replication = paire.get("replication_suffisante")
        fidelite = paire.get("fidelite_train_evaluation")
        if type(support) is not int or support < 0:
            raise ErreurComparaisonHypotheses("support_invalide")
        if effet is not None and (isinstance(effet, bool) or not isinstance(effet, (int, float))):
            raise ErreurComparaisonHypotheses("effet_invalide")
        if type(depasse) is not bool or type(replication) is not bool:
            raise ErreurComparaisonHypotheses("indicateurs_paire_invalides")
        if fidelite is not None and (isinstance(fidelite, bool) or not isinstance(fidelite, (int, float)) or not 0 <= fidelite <= 1):
            raise ErreurComparaisonHypotheses("fidelite_train_evaluation_invalide")
        scores[cle] = {
            "support": support,
            "effet": None if effet is None else float(effet),
            "depasse_controle": depasse,
            "replication": replication,
            "fidelite": None if fidelite is None else float(fidelite),
        }
    return {
        "hypothese_id": identifiant,
        "empreinte_evaluation": empreinte,
        "concept_id": concept.get("concept_id"),
        "statut_p87": concept.get("statut_audit"),
        "paires": scores,
    }


def _resume(hypothese: dict, support_minimal: int) -> dict:
    paires = list(hypothese["paires"].values())
    supports = [p["support"] for p in paires]
    effets = [p["effet"] for p in paires if p["effet"] is not None]
    taux_controle = sum(p["depasse_controle"] for p in paires) / len(paires)
    fidelites = [p["fidelite"] for p in paires if p["fidelite"] is not None]
    fidelite_moyenne = sum(fidelites) / len(fidelites) if len(fidelites) == len(paires) else None
    suffisantes = all(p["replication"] and p["support"] >= support_minimal for p in paires) and fidelite_moyenne is not None
    return {
        "hypothese_id": hypothese["hypothese_id"],
        "concept_id": hypothese["concept_id"],
        "statut_p87": hypothese["statut_p87"],
        "nombre_paires": len(paires),
        "support_documents_minimal_observe": min(supports),
        "support_documents_moyen": sum(supports) / len(supports),
        "effet_moyen_observe_moins_controle": (
            sum(effets) / len(effets) if len(effets) == len(paires) else None
        ),
        "proportion_paires_au_dessus_controle_95": taux_controle,
        "fidelite_train_evaluation_moyenne": fidelite_moyenne,
        "replication_suffisante": suffisantes,
    }


def _domine(a: dict, b: dict) -> bool:
    """Vrai si A est au moins aussi bon sur les quatre indicateurs, et strictement meilleur sur un."""
    ma = (
        a["support_documents_minimal_observe"],
        a["effet_moyen_observe_moins_controle"],
        a["proportion_paires_au_dessus_controle_95"],
        a["fidelite_train_evaluation_moyenne"],
    )
    mb = (
        b["support_documents_minimal_observe"],
        b["effet_moyen_observe_moins_controle"],
        b["proportion_paires_au_dessus_controle_95"],
        b["fidelite_train_evaluation_moyenne"],
    )
    if any(x is None for x in ma + mb):
        return False
    return all(x >= y for x, y in zip(ma, mb)) and any(x > y for x, y in zip(ma, mb))


def comparer_hypotheses(
    hypotheses: Iterable[Mapping[str, Any]],
    *,
    support_documents_minimal: int = 2,
) -> dict:
    """Compare des rapports P87 calculés sur le même corpus et les mêmes paires."""
    if type(support_documents_minimal) is not int or support_documents_minimal < 2:
        raise ErreurComparaisonHypotheses("support_documents_minimal_invalide")
    entrees = list(hypotheses)
    if len(entrees) < 2:
        raise ErreurComparaisonHypotheses("au_moins_deux_hypotheses_requises")
    if any(not isinstance(x, Mapping) for x in entrees):
        raise ErreurComparaisonHypotheses("hypothese_invalide")
    extraites = [_extraire_hypothese(x) for x in entrees]
    ids = [x["hypothese_id"] for x in extraites]
    if len(set(ids)) != len(ids):
        raise ErreurComparaisonHypotheses("identifiant_hypothese_duplique")
    empreintes = {x["empreinte_evaluation"] for x in extraites}
    if len(empreintes) != 1:
        raise ErreurComparaisonHypotheses("corpus_evaluation_different")
    paires = {frozenset(x["paires"]) for x in extraites}
    if len(paires) != 1:
        raise ErreurComparaisonHypotheses("paires_comparees_differentes")

    resumes = [_resume(x, support_documents_minimal) for x in extraites]
    comparaisons = []
    for i, a in enumerate(resumes):
        for b in resumes[i + 1:]:
            if not a["replication_suffisante"] or not b["replication_suffisante"]:
                statut = "COMPARAISON_INSUFFISANTE"
                dominant = None
            elif _domine(a, b):
                statut, dominant = "DOMINATION_EXPLORATOIRE", a["hypothese_id"]
            elif _domine(b, a):
                statut, dominant = "DOMINATION_EXPLORATOIRE", b["hypothese_id"]
            else:
                statut, dominant = "NON_DEPARTAGE", None
            comparaisons.append({
                "hypothese_a": a["hypothese_id"],
                "hypothese_b": b["hypothese_id"],
                "statut": statut,
                "hypothese_dominante_exploratoire": dominant,
            })

    charge = {
        "empreinte_evaluation": next(iter(empreintes)),
        "hypotheses": sorted(ids),
        "paires": sorted("|".join(sorted(x)) for x in next(iter(paires))),
        "support_documents_minimal": support_documents_minimal,
    }
    return {
        "schema": SCHEMA_P88,
        "empreinte_comparaison": _empreinte_objet(charge),
        "empreinte_evaluation_commune": next(iter(empreintes)),
        "hypotheses": resumes,
        "comparaisons": comparaisons,
        "decision_automatique": None,
        "interpretation_semantique": None,
        "limites": [
            "La domination est exploratoire et dépend des indicateurs choisis.",
            "Les rapports doivent provenir d'hypothèses préspécifiées et du même corpus.",
            "Les contrôles P87 ne constituent pas un modèle nul universel.",
            "Une hypothèse dominante n'est ni une vérité ni une validation humaine.",
            "Les hypothèses non départagées doivent rester concurrentes.",
        ],
    }
