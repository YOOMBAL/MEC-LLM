# -*- coding: utf-8 -*-
"""D5-P113 — incertitude binomiale et comparaison appariée des systèmes."""
from __future__ import annotations
from math import comb
from pathlib import Path
import sys

_D = Path(__file__).resolve().parents[1] / "d5_p111"
if str(_D) not in sys.path:
    sys.path.insert(0, str(_D))
from evaluateur_comparatif import comparer_systemes

SCHEMA = "MEC-LLM-D5-P113-v1"
Z95 = 1.959963984540054
class ErreurP113(ValueError):
    pass

def intervalle_wilson(succes, total, z=Z95):
    if type(succes) is not int or type(total) is not int or total < 0 or succes < 0 or succes > total:
        raise ErreurP113("comptages_binomiaux_invalides")
    if total == 0:
        return {"lower": 0.0, "upper": 0.0, "n": 0, "successes": 0}
    p = succes / total
    z2 = z * z
    denom = 1 + z2 / total
    centre = (p + z2 / (2 * total)) / denom
    marge = z * ((p * (1 - p) / total + z2 / (4 * total * total)) ** 0.5) / denom
    lower = 0.0 if succes == 0 else max(0.0, centre - marge)
    upper = 1.0 if succes == total else min(1.0, centre + marge)
    return {"lower": lower, "upper": upper, "n": total, "successes": succes}

def _mcnemar_exact(a_seul, b_seul):
    n = a_seul + b_seul
    if n == 0:
        return 1.0
    k = min(a_seul, b_seul)
    tail = sum(comb(n, i) for i in range(k + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)

def analyser_incertitude(cas_evaluation, references, predictions_par_systeme,
                         partition, cas_train=None):
    """Ajoute IC Wilson et tests exacts appariés aux mesures P111."""
    try:
        base = comparer_systemes(cas_evaluation, references,
                                 predictions_par_systeme, partition, cas_train)
    except (TypeError, ValueError) as exc:
        raise ErreurP113("entrees_non_valides:" + str(exc)) from exc
    ids = sorted(references)
    correct = {}
    systemes = {}
    for name, rows in predictions_par_systeme.items():
        by_id = {x["case_id"]: x for x in rows}
        correct[name] = {cid: (not by_id[cid]["abstain"] and
                               by_id[cid]["prediction"] == references[cid])
                         for cid in ids}
        m = base["systems"][name]["metrics"]
        systemes[name] = {
            "metrics": m,
            "intervals_95_wilson": {
                "coverage": intervalle_wilson(m["covered"], m["total"]),
                "accuracy_all": intervalle_wilson(m["correct"], m["total"]),
                "accuracy_covered": intervalle_wilson(m["correct"], m["covered"]),
            },
            "interpretation": "IC binomiaux descriptifs ; indépendance des cas non garantie."
        }
    comparaisons = {}
    names = sorted(correct)
    for i, left in enumerate(names):
        for right in names[i+1:]:
            left_only = sum(correct[left][cid] and not correct[right][cid] for cid in ids)
            right_only = sum(correct[right][cid] and not correct[left][cid] for cid in ids)
            n = len(ids)
            comparaisons[left + "_vs_" + right] = {
                "n_cases": n,
                "left_correct_right_not": left_only,
                "right_correct_left_not": right_only,
                "difference_accuracy_left_minus_right": (left_only-right_only)/n if n else 0.0,
                "mcnemar_exact_two_sided_p": _mcnemar_exact(left_only, right_only),
                "correctness_definition": "correcte si prédiction non abstentionniste égale à la référence",
                "multiple_comparison_correction": "non_appliquee",
            }
    return {
        "schema": SCHEMA, "partition": partition,
        "base_p111": base, "systems": systemes,
        "paired_comparisons": comparaisons,
        "limits": [
            "Les intervalles supposent des observations binomiales et ne corrigent pas une dépendance entre phrases d'un même document.",
            "Le test exact de McNemar compare des décisions appariées ; il ne prouve pas une supériorité générale.",
            "Aucune correction des comparaisons multiples n'est appliquée.",
            "Les intervalles ne compensent pas un jeu synthétique, petit ou non représentatif.",
        ],
    }
