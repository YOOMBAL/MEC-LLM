# -*- coding: utf-8 -*-
"""D5-P120 — bootstrap par document pour la comparaison M/A.

Rééchantillonne les documents entiers avec remise. Toutes les phrases d'un
document tiré restent groupées. Une provenance documentaire manquante rend
l'analyse NON_ESTIMABLE plutôt que d'inventer des grappes.
"""
from __future__ import annotations

import random
from typing import Any

SCHEMA = "MEC-LLM-D5-P120-v1"
SCHEMA_P117 = "MEC-LLM-D5-P117-v1"


class ErreurP120(ValueError):
    """Rapport P117 ou correspondance cas/document incompatible."""


def _quantile(values: list[float], probability: float) -> float:
    if not values:
        raise ErreurP120("distribution_bootstrap_vide")
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    weight = position - lower
    return ordered[lower] * (1.0 - weight) + ordered[upper] * weight


def _intervalle(values: list[float]) -> dict:
    return {
        "lower": _quantile(values, 0.025),
        "median": _quantile(values, 0.5),
        "upper": _quantile(values, 0.975),
        "valid_replicates": len(values),
        "method": "PERCENTILE_CLUSTER_BOOTSTRAP_95",
    }


def _valider_rapport(report: Any) -> tuple[dict, dict, list[str], list[str]]:
    if not isinstance(report, dict) or report.get("schema") != SCHEMA_P117:
        raise ErreurP120("rapport_p117_invalide")
    systems = report.get("systems")
    if not isinstance(systems, dict) or set(systems) != {"M", "A"}:
        raise ErreurP120("rapport_M_A_requis")
    m_cases = systems["M"].get("cases")
    a_cases = systems["A"].get("cases")
    if not isinstance(m_cases, dict) or not isinstance(a_cases, dict):
        raise ErreurP120("cases_p117_objets_requis")
    if set(m_cases) != set(a_cases):
        raise ErreurP120("case_ids_m_a_differents")
    ids = sorted(m_cases)
    if not ids:
        raise ErreurP120("aucun_cas")
    for cid in ids:
        for name, cases in (("M", m_cases), ("A", a_cases)):
            item = cases[cid]
            if not isinstance(item, dict) or type(item.get("case_correct")) is not bool:
                raise ErreurP120("case_correct_booleen_requis:" + name + ":" + cid)
            dimensions = item.get("dimensions", {})
            if not isinstance(dimensions, dict):
                raise ErreurP120("dimensions_objet_requis:" + cid)
            for dim, result in dimensions.items():
                if not isinstance(result, dict) or type(result.get("ok")) is not bool:
                    raise ErreurP120("verdict_dimension_booleen_requis:" + cid + ":" + dim)
        dimensions_m = set(m_cases[cid].get("dimensions", {}))
        dimensions_a = set(a_cases[cid].get("dimensions", {}))
        if dimensions_m != dimensions_a:
            raise ErreurP120("dimensions_applicables_m_a_differentes:" + cid)
    dimension_names = sorted({
        dim for cid in ids for dim in m_cases[cid].get("dimensions", {})
    })
    return m_cases, a_cases, ids, dimension_names


def analyser_bootstrap_documents(
    report_p117: dict,
    document_by_case: dict[str, str] | None,
    *,
    n_bootstrap: int = 2000,
    seed: int = 20270102,
) -> dict:
    """Estime les IC M/A en rééchantillonnant les documents, non les phrases."""
    m_cases, a_cases, ids, dimension_names = _valider_rapport(report_p117)
    if type(n_bootstrap) is not int or not 100 <= n_bootstrap <= 20000:
        raise ErreurP120("n_bootstrap_doit_etre_entre_100_et_20000")
    if type(seed) is not int:
        raise ErreurP120("seed_entier_requis")

    if document_by_case is None or not isinstance(document_by_case, dict):
        return {
            "schema": SCHEMA,
            "status": "NON_ESTIMABLE",
            "reason": "DOCUMENT_ID_MANQUANT",
            "case_count": len(ids),
            "cluster_count": 0,
            "n_bootstrap_requested": n_bootstrap,
            "seed": seed,
            "metrics": {},
            "warnings": [
                "P120 ne déduit jamais le document d'origine depuis la phrase.",
                "Aucun intervalle par grappes n'est calculé sans provenance documentaire."
            ],
        }
    if set(document_by_case) != set(ids):
        missing = sorted(set(ids) - set(document_by_case))
        extra = sorted(set(document_by_case) - set(ids))
        return {
            "schema": SCHEMA,
            "status": "NON_ESTIMABLE",
            "reason": "DOCUMENT_ID_INCOMPLET_OU_SUPPLEMENTAIRE",
            "case_count": len(ids),
            "cluster_count": len({v for v in document_by_case.values() if isinstance(v, str)}),
            "missing_case_ids": missing,
            "extra_case_ids": extra,
            "n_bootstrap_requested": n_bootstrap,
            "seed": seed,
            "metrics": {},
            "warnings": [
                "Chaque case_id doit être rattaché à un document source vérifié.",
                "Aucune attribution documentaire n'est inventée."
            ],
        }
    if any(not isinstance(v, str) or not v.strip() for v in document_by_case.values()):
        raise ErreurP120("document_id_texte_non_vide_requis")

    documents: dict[str, list[str]] = {}
    for cid in ids:
        documents.setdefault(document_by_case[cid].strip(), []).append(cid)
    document_ids = sorted(documents)
    if len(document_ids) < 2:
        return {
            "schema": SCHEMA,
            "status": "NON_ESTIMABLE",
            "reason": "MOINS_DE_DEUX_DOCUMENTS_INDEPENDANTS",
            "case_count": len(ids),
            "cluster_count": len(document_ids),
            "n_bootstrap_requested": n_bootstrap,
            "seed": seed,
            "metrics": {},
            "warnings": [
                "Un bootstrap par documents exige au moins deux grappes.",
                "La présence de deux documents ne prouve pas leur indépendance éditoriale."
            ],
        }

    def strict_accuracy(sampled_ids: list[str], name: str) -> float:
        return sum(
            (m_cases if name == "M" else a_cases)[cid]["case_correct"]
            for cid in sampled_ids
        ) / len(sampled_ids)

    def dimension_accuracy(sampled_ids: list[str], name: str, dim: str) -> float | None:
        cases = m_cases if name == "M" else a_cases
        eligible = [cid for cid in sampled_ids if dim in cases[cid].get("dimensions", {})]
        if not eligible:
            return None
        return sum(cases[cid]["dimensions"][dim]["ok"] for cid in eligible) / len(eligible)

    rng = random.Random(seed)
    strict_values = {"M": [], "A": [], "M_minus_A": []}
    dimension_values = {
        dim: {"M": [], "A": [], "M_minus_A": []}
        for dim in dimension_names
    }
    for _ in range(n_bootstrap):
        chosen_docs = [rng.choice(document_ids) for _ in document_ids]
        sampled_ids = [
            cid for doc_id in chosen_docs for cid in documents[doc_id]
        ]
        score_m = strict_accuracy(sampled_ids, "M")
        score_a = strict_accuracy(sampled_ids, "A")
        strict_values["M"].append(score_m)
        strict_values["A"].append(score_a)
        strict_values["M_minus_A"].append(score_m - score_a)

        for dim in dimension_names:
            d_m = dimension_accuracy(sampled_ids, "M", dim)
            d_a = dimension_accuracy(sampled_ids, "A", dim)
            if d_m is not None and d_a is not None:
                dimension_values[dim]["M"].append(d_m)
                dimension_values[dim]["A"].append(d_a)
                dimension_values[dim]["M_minus_A"].append(d_m - d_a)

    strict_point = {
        "M": sum(m_cases[cid]["case_correct"] for cid in ids) / len(ids),
        "A": sum(a_cases[cid]["case_correct"] for cid in ids) / len(ids),
    }
    strict_point["M_minus_A"] = strict_point["M"] - strict_point["A"]
    strict_report = {
        name: {"point_estimate": strict_point[name], "bootstrap_95": _intervalle(vals)}
        for name, vals in strict_values.items()
    }

    dimension_report = {}
    for dim in dimension_names:
        values = {}
        for name in ("M", "A"):
            cases = m_cases if name == "M" else a_cases
            eligible = [cid for cid in ids if dim in cases[cid].get("dimensions", {})]
            point = (
                sum(cases[cid]["dimensions"][dim]["ok"] for cid in eligible) / len(eligible)
                if eligible else None
            )
            boot = dimension_values[dim][name]
            values[name] = {
                "point_estimate": point,
                "applicable_cases": len(eligible),
                "bootstrap_95": _intervalle(boot) if boot else None,
            }
        point_diff = (
            values["M"]["point_estimate"] - values["A"]["point_estimate"]
            if values["M"]["point_estimate"] is not None
            and values["A"]["point_estimate"] is not None else None
        )
        values["M_minus_A"] = {
            "point_estimate": point_diff,
            "bootstrap_95": (
                _intervalle(dimension_values[dim]["M_minus_A"])
                if dimension_values[dim]["M_minus_A"] else None
            ),
        }
        dimension_report[dim] = values

    return {
        "schema": SCHEMA,
        "status": "ESTIMATED_CLUSTER_BOOTSTRAP",
        "case_count": len(ids),
        "cluster_count": len(document_ids),
        "cluster_sizes": {doc: len(documents[doc]) for doc in document_ids},
        "n_bootstrap_requested": n_bootstrap,
        "seed": seed,
        "strict_accuracy": strict_report,
        "by_dimension": dimension_report,
        "methodology": {
            "unit_of_resampling": "DOCUMENT",
            "sampling": "sample K document IDs with replacement, K = number of unique documents",
            "within_document": "all cases in a sampled document stay together",
            "interval": "percentile bootstrap 2.5%-97.5%",
            "difference_orientation": "M minus A",
        },
        "warnings": [
            "L'indépendance des documents entre eux n'est pas garantie par un document_id.",
            "Le bootstrap ne corrige pas un corpus biaisé, petit ou conçu par les auteurs.",
            "Avec peu de documents, les intervalles peuvent être instables et sous-estimer l'incertitude.",
            "Les dimensions sans cas applicable dans un rééchantillonnage sont omises pour cette réplication ; le nombre de réplications valides est rapporté.",
            "Une VAL indépendante et une réplication externe restent nécessaires."
        ],
    }
