# -*- coding: utf-8 -*-
"""D5-P119 — incertitude et tests appariés pour la comparaison dimensionnelle M/A.

Entrée : rapport P117 déjà produit après génération/scellement des prédictions.
Aucune phrase ni référence brute n'est transmise à ce module.
"""
from __future__ import annotations

from math import comb
from typing import Any

SCHEMA = "MEC-LLM-D5-P119-v1"
Z95 = 1.959963984540054
SYSTEMES = ("M", "A")
DIMENSIONS = tuple(f"D{i}" for i in range(1, 8))


class ErreurP119(ValueError):
    """Rapport P117 incompatible ou données statistiques incohérentes."""


def _compte(valeur: Any, champ: str) -> int:
    if type(valeur) is not int or valeur < 0:
        raise ErreurP119(champ + "_entier_positif_ou_nul_requis")
    return valeur


def intervalle_wilson(succes: int, total: int, z: float = Z95) -> dict:
    """Intervalle bilatéral Wilson, valide y compris les cas 0/n et n/n."""
    succes = _compte(succes, "succes")
    total = _compte(total, "total")
    if succes > total:
        raise ErreurP119("succes_superieur_total")
    if not isinstance(z, (int, float)) or z <= 0:
        raise ErreurP119("z_positif_requis")
    if total == 0:
        return {"lower": 0.0, "upper": 0.0, "n": 0, "successes": 0}
    p = succes / total
    z2 = z * z
    denom = 1 + z2 / total
    centre = (p + z2 / (2 * total)) / denom
    marge = z * (
        (p * (1 - p) / total + z2 / (4 * total * total)) ** 0.5
    ) / denom
    lower = 0.0 if succes == 0 else max(0.0, centre - marge)
    upper = 1.0 if succes == total else min(1.0, centre + marge)
    return {
        "lower": lower,
        "upper": upper,
        "n": total,
        "successes": succes,
        "method": "WILSON_95_TWO_SIDED",
    }


def mcnemar_exact_bilateral(m_seul_correct: int, a_seul_correct: int) -> float:
    """p exacte bilatérale sous Binomiale(n_discordant, 0.5)."""
    m = _compte(m_seul_correct, "m_seul_correct")
    a = _compte(a_seul_correct, "a_seul_correct")
    n = m + a
    if n == 0:
        return 1.0
    k = min(m, a)
    tail = sum(comb(n, j) for j in range(k + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)


def correction_holm(p_values: dict[str, float]) -> dict[str, float]:
    """Holm-Bonferroni, p-values ajustées monotones, ordre de sortie stable."""
    if not isinstance(p_values, dict):
        raise ErreurP119("p_values_objet_requis")
    for name, value in p_values.items():
        if not isinstance(name, str) or not name:
            raise ErreurP119("nom_test_invalide")
        if not isinstance(value, (int, float)) or not 0.0 <= value <= 1.0:
            raise ErreurP119("p_value_hors_intervalle")
    m = len(p_values)
    ordered = sorted(p_values.items(), key=lambda item: (item[1], item[0]))
    adjusted = {}
    running_max = 0.0
    for rank, (name, p_value) in enumerate(ordered, start=1):
        candidate = min(1.0, (m - rank + 1) * float(p_value))
        running_max = max(running_max, candidate)
        adjusted[name] = running_max
    return {name: adjusted[name] for name in sorted(adjusted)}


def _rapport_valide(report: Any) -> dict:
    if not isinstance(report, dict) or report.get("schema") != "MEC-LLM-D5-P117-v1":
        raise ErreurP119("rapport_p117_invalide")
    systems = report.get("systems")
    if not isinstance(systems, dict) or set(systems) != set(SYSTEMES):
        raise ErreurP119("rapport_doit_contenir_exactement_M_et_A")
    for name in SYSTEMES:
        system = systems[name]
        if not isinstance(system, dict):
            raise ErreurP119("rapport_systeme_objet_requis:" + name)
        metrics = system.get("metrics")
        cases = system.get("cases")
        dims = system.get("dimension_metrics")
        if not isinstance(metrics, dict) or not isinstance(cases, dict) or not isinstance(dims, dict):
            raise ErreurP119("sections_rapport_manquantes:" + name)
        for key in ("total_cases", "expected_rep_cases", "strict_correct_cases",
                    "fully_correct_reps", "predicted_rep_cases"):
            _compte(metrics.get(key), name + "." + key)
        for cid, detail in cases.items():
            if not isinstance(cid, str) or not cid or not isinstance(detail, dict):
                raise ErreurP119("detail_cas_invalide:" + name)
            if type(detail.get("case_correct")) is not bool:
                raise ErreurP119("case_correct_booleen_requis:" + name + ":" + cid)
            case_dims = detail.get("dimensions", {})
            if not isinstance(case_dims, dict):
                raise ErreurP119("dimensions_par_cas_objet_requis:" + cid)
            for dim, result in case_dims.items():
                if dim not in DIMENSIONS or not isinstance(result, dict) or type(result.get("ok")) is not bool:
                    raise ErreurP119("resultat_dimension_invalide:" + cid + ":" + str(dim))
        for dim, values in dims.items():
            if not isinstance(values, dict):
                raise ErreurP119("dimension_metric_objet_requis:" + dim)
            _compte(values.get("passed"), name + "." + dim + ".passed")
            _compte(values.get("total"), name + "." + dim + ".total")
            if values["passed"] > values["total"]:
                raise ErreurP119("passed_superieur_total:" + name + "." + dim)
    ids_m = set(systems["M"]["cases"])
    ids_a = set(systems["A"]["cases"])
    if ids_m != ids_a:
        raise ErreurP119("case_ids_m_a_non_identiques")
    for cid in ids_m:
        dims_m = set(systems["M"]["cases"][cid].get("dimensions", {}))
        dims_a = set(systems["A"]["cases"][cid].get("dimensions", {}))
        if dims_m != dims_a:
            raise ErreurP119("dimensions_applicables_m_a_non_identiques:" + cid)
    return report


def _resume_systeme(system: dict) -> dict:
    metrics = system["metrics"]
    wilson = {
        "strict_accuracy_all_cases": intervalle_wilson(
            metrics["strict_correct_cases"], metrics["total_cases"]
        ),
        "semantic_accuracy_expected_rep_cases": intervalle_wilson(
            metrics["fully_correct_reps"], metrics["expected_rep_cases"]
        ),
        "coverage_on_expected_rep_cases": intervalle_wilson(
            metrics["predicted_rep_cases"], metrics["expected_rep_cases"]
        ),
        "fully_correct_given_prediction": intervalle_wilson(
            metrics["fully_correct_reps"], metrics["predicted_rep_cases"]
        ),
    }
    dimensions = {}
    for dim, values in sorted(system["dimension_metrics"].items()):
        dimensions[dim] = {
            "wilson_95": intervalle_wilson(values["passed"], values["total"]),
            "passed": values["passed"],
            "total": values["total"],
            "accuracy": values["accuracy"],
            "denominator_note": values.get("denominator_note"),
        }
    return {
        "metrics": metrics,
        "wilson_95": wilson,
        "dimensions": dimensions,
    }


def _pairwise_counts(cases_m: dict, cases_a: dict, dimension: str | None = None) -> dict:
    eligible = []
    for cid in sorted(cases_m):
        m, a = cases_m[cid], cases_a[cid]
        if dimension is None:
            eligible.append((cid, m["case_correct"], a["case_correct"]))
        else:
            dims_m = m.get("dimensions", {})
            dims_a = a.get("dimensions", {})
            if dimension in dims_m and dimension in dims_a:
                eligible.append((cid, dims_m[dimension]["ok"], dims_a[dimension]["ok"]))
    m_only = sum(m_ok and not a_ok for _, m_ok, a_ok in eligible)
    a_only = sum(a_ok and not m_ok for _, m_ok, a_ok in eligible)
    n = len(eligible)
    m_correct = sum(m_ok for _, m_ok, _ in eligible)
    a_correct = sum(a_ok for _, _, a_ok in eligible)
    return {
        "n_common_cases": n,
        "M_correct": m_correct,
        "A_correct": a_correct,
        "M_only_correct": m_only,
        "A_only_correct": a_only,
        "discordant_cases": m_only + a_only,
        "difference_accuracy_M_minus_A": (
            (m_correct - a_correct) / n if n else 0.0
        ),
        "mcnemar_exact_two_sided_p": mcnemar_exact_bilateral(m_only, a_only),
        "case_ids": [cid for cid, _, _ in eligible],
    }


def analyser_statistique_m_a(report_p117: dict) -> dict:
    """Construit IC par système et tests appariés M/A par dimension et global."""
    report = _rapport_valide(report_p117)
    m, a = report["systems"]["M"], report["systems"]["A"]
    systems = {
        "M": _resume_systeme(m),
        "A": _resume_systeme(a),
    }

    paired = {"strict_case_correctness": _pairwise_counts(m["cases"], a["cases"])}
    available_dims = sorted(
        set(m["dimension_metrics"]) & set(a["dimension_metrics"]) & set(DIMENSIONS)
    )
    for dim in available_dims:
        paired[dim] = _pairwise_counts(m["cases"], a["cases"], dim)

    raw_p = {name: values["mcnemar_exact_two_sided_p"] for name, values in paired.items()}
    adjusted = correction_holm(raw_p)
    for name, values in paired.items():
        values["holm_adjusted_p"] = adjusted[name]
        values["multiple_comparisons_family"] = (
            "correctness_overall_plus_all_dimensions_available"
        )

    return {
        "schema": SCHEMA,
        "systems": systems,
        "paired_comparisons_M_vs_A": paired,
        "multiple_comparison_control": {
            "method": "HOLM_BONFERRONI",
            "family_size": len(raw_p),
            "raw_p_values": raw_p,
            "adjusted_p_values": adjusted,
            "alpha_reference": 0.05,
            "interpretation": "p-values descriptives ; ne démontrent ni causalité ni supériorité générale.",
        },
        "methodology": {
            "confidence_intervals": "Wilson bilatéral à 95 %",
            "paired_test": "McNemar exact bilatéral sur les cas discordants",
            "strict_correctness": "case_correct P117, incluant une abstention seulement si elle est attendue",
            "dimension_correctness": "dimension.ok P117 ; seulement les cas où cette dimension est applicable",
            "same_cases": True,
            "same_references": True,
        },
        "limits": [
            "Les tests et intervalles sont descriptifs sur l'échantillon transmis.",
            "Les phrases d'un même document peuvent être dépendantes ; aucun ajustement par grappes n'est réalisé.",
            "La correction de Holm contrôle la famille de comparaisons listée, pas les choix d'hypothèses faits après observation des données.",
            "Un très petit échantillon donne des intervalles larges et des tests peu puissants.",
            "Aucune VAL indépendante, réplication externe ou découverte linguistique n'est établie par ce calcul.",
        ],
    }
