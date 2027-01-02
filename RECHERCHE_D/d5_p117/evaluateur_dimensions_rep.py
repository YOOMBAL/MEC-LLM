# -*- coding: utf-8 -*-
"""D5-P117 — notation dimensionnelle des REPs MEC V61 (D1-D7).

Le prédicteur ne reçoit que les cas. Les références sont lues uniquement par ce
scorer, après scellement externe des prédictions. Le module réutilise le
ValideurSemantique V61 pour les dimensions D1-D7 et le comparateur D3 pour le
contrôle source-aware des inventions potentielles.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
V61 = ROOT / "V61_EXPERIMENTAL"
for dossier in (V61 / "modules", V61 / "ETAPE_D"):
    if str(dossier) not in sys.path:
        sys.path.insert(0, str(dossier))

from mec_validateur_semantique_v61 import ValideurSemantique  # noqa: E402
from comparateur_d3 import Comparateur as ComparateurD3  # noqa: E402

SCHEMA = "MEC-LLM-D5-P117-v1"
PARTITIONS = {"DEV", "VALIDATION", "TEST", "VAL-AVEUGLE"}
DIMENSIONS = {
    "D1": {"evenements"},
    "D2": {"negations", "double_negations"},
    "D3": {"quantites", "unité_exigee"},
    "D4": {"evenements", "ordre"},
    "D5": {"references"},
    "D6": {"conditions", "aucune_causalite"},
    "D7": {
        "comparaisons", "interrogations", "ambiguis_conserves",
        "incertitudes_presentes", "incertitudes_origine",
        "inconnu_non_invente", "champs_inconnus",
    },
}
LIST_FIELDS = {
    "evenements", "negations", "double_negations", "quantites", "conditions",
    "references", "comparaisons", "interrogations", "ambiguis_conserves",
    "incertitudes_origine", "champs_inconnus", "ordre",
}
SYSTEM_OUTPUT_FIELDS = {
    "case_id", "prediction", "abstain", "rule_ids", "evidence_ids", "diagnostics"
}


class ErreurP117(ValueError):
    """Données d'évaluation REP ou contrats non conformes."""


def _texte(v: Any, champ: str) -> str:
    if not isinstance(v, str) or not v.strip():
        raise ErreurP117(champ + "_texte_non_vide_requis")
    return v.strip()


def _obj(v: Any, champ: str) -> dict:
    if not isinstance(v, dict):
        raise ErreurP117(champ + "_objet_requis")
    return v


def _ids_uniques(lignes: Any, champ: str) -> dict[str, dict]:
    if not isinstance(lignes, list) or not lignes:
        raise ErreurP117(champ + "_liste_non_vide_requise")
    resultat = {}
    for item in lignes:
        _obj(item, champ + "_item")
        cid = _texte(item.get("case_id"), champ + "_case_id")
        if cid in resultat:
            raise ErreurP117(champ + "_case_id_duplique")
        resultat[cid] = item
    return resultat


def _vocabulaire_surface(surface: str) -> list[str]:
    # Tokeniseur de preuve minimal indépendant de M13 ; sert uniquement à
    # vérifier si une assertion lexicale est ancrée dans les caractères source.
    return re.findall(
        r"[A-Za-zÀ-ÿ]+(?:['’][A-Za-zÀ-ÿ]+)?|[0-9]+(?:[.,][0-9]+)?",
        surface.casefold(),
    )


def _valider_dimensions(dimensions: Any) -> dict:
    dims = _obj(dimensions, "expected_dimensions")
    if not dims:
        raise ErreurP117("au_moins_une_dimension_attendue_requise")
    resultat = {}
    for nom, contenu in dims.items():
        if nom not in DIMENSIONS:
            raise ErreurP117("dimension_inconnue:" + str(nom))
        spec = _obj(contenu, nom)
        extras = set(spec) - DIMENSIONS[nom]
        if extras:
            raise ErreurP117("champs_dimension_non_autorises:" + nom + ":" + ",".join(sorted(extras)))
        if not spec:
            raise ErreurP117("dimension_sans_critere:" + nom)
        for cle, valeur in spec.items():
            if cle in LIST_FIELDS and not isinstance(valeur, list):
                raise ErreurP117(nom + "." + cle + "_liste_requise")
            if cle in {"unité_exigee", "aucune_causalite",
                       "incertitudes_presentes", "inconnu_non_invente"} and type(valeur) is not bool:
                raise ErreurP117(nom + "." + cle + "_booleen_requis")
        resultat[nom] = spec
    return resultat


def _valider_cas(cas: list[dict]) -> dict[str, dict]:
    if not isinstance(cas, list) or not cas:
        raise ErreurP117("cas_liste_non_vide_requise")
    out = {}
    allowed = {"case_id", "input", "partition", "category"}
    forbidden = {"expected", "reference", "references", "label", "labels"}
    for item in cas:
        _obj(item, "case")
        if set(item) & forbidden:
            raise ErreurP117("reference_ou_label_interdit_dans_cas")
        if set(item) - allowed:
            raise ErreurP117("champ_cas_inattendu")
        cid = _texte(item.get("case_id"), "case_id")
        if cid in out:
            raise ErreurP117("case_id_duplique")
        surface = item.get("input")
        if not isinstance(surface, str) or not surface.strip():
            raise ErreurP117("input_surface_non_vide_requise")
        partition = _texte(item.get("partition"), "partition")
        if partition not in PARTITIONS:
            raise ErreurP117("partition_non_autorisee:" + partition)
        category = _texte(item.get("category"), "category")
        out[cid] = {
            "case_id": cid, "input": surface,
            "partition": partition, "category": category,
        }
    return out


def _valider_references(references: list[dict], case_ids: set[str]) -> dict[str, dict]:
    refs = _ids_uniques(references, "references")
    if set(refs) != case_ids:
        raise ErreurP117("ids_references_differents_des_cas")
    resultat = {}
    for cid, item in refs.items():
        if set(item) != {"case_id", "expected"}:
            raise ErreurP117("reference_schema_invalide")
        expected = _obj(item["expected"], "expected")
        if set(expected) != {"abstain", "dimensions"}:
            raise ErreurP117("expected_champs_invalides")
        if type(expected["abstain"]) is not bool:
            raise ErreurP117("expected_abstain_booleen_requis")
        dims = _valider_dimensions(expected["dimensions"])
        if expected["abstain"] and dims:
            raise ErreurP117("abstention_attendue_ne_doit_pas_exiger_dimensions")
        if not expected["abstain"] and not dims:
            raise ErreurP117("sens_determine_doit_avoir_dimensions_attendues")
        resultat[cid] = {"abstain": expected["abstain"], "dimensions": dims}
    return resultat


def _valider_predictions(predictions: list[dict], case_ids: set[str]) -> dict[str, dict]:
    preds = _ids_uniques(predictions, "predictions")
    if set(preds) != case_ids:
        raise ErreurP117("ids_predictions_differents_des_cas")
    resultat = {}
    for cid, item in preds.items():
        if set(item) - SYSTEM_OUTPUT_FIELDS:
            raise ErreurP117("prediction_champ_inattendu")
        for required in ("case_id", "prediction", "abstain", "rule_ids", "evidence_ids"):
            if required not in item:
                raise ErreurP117("prediction_champ_manquant:" + required)
        if type(item["abstain"]) is not bool:
            raise ErreurP117("prediction_abstain_booleen_requis")
        if item["abstain"]:
            if item["prediction"] is not None:
                raise ErreurP117("prediction_abstention_doit_etre_null")
        elif not isinstance(item["prediction"], dict):
            raise ErreurP117("prediction_rep_objet_requis; multi_rep_non_supporte")
        for cle in ("rule_ids", "evidence_ids"):
            if not isinstance(item[cle], list) or any(
                not isinstance(v, str) or not v.strip() for v in item[cle]
            ):
                raise ErreurP117(cle + "_liste_de_textes_requise")
        if "diagnostics" in item and not isinstance(item["diagnostics"], dict):
            raise ErreurP117("prediction_diagnostics_objet_requis")
        resultat[cid] = item
    return resultat


def _attendu_comparateur_d3(surface: str, dimensions: dict) -> dict:
    """Traduit D1-D7 vers les champs lus par le contrôle d'inventions D3."""
    attendu = {
        "_texte": surface,
        "_vocab": _vocabulaire_surface(surface),
        "evenements": [],
        "negations": [],
        "double_negations": [],
        "quantites": [],
        "conditions": [],
        "interrogations": [],
        "references": [],
        "comparaisons": [],
        "entites_presentes": [],
        "incertitudes_origine": [],
    }
    for nom in ("D1", "D4"):
        attendu["evenements"].extend(dimensions.get(nom, {}).get("evenements", []))
    # Déduplication stable des événements répétés dans D1/D4.
    seen = set()
    uniques = []
    for ev in attendu["evenements"]:
        cle = json.dumps(ev, ensure_ascii=False, sort_keys=True)
        if cle not in seen:
            seen.add(cle)
            uniques.append(ev)
    attendu["evenements"] = uniques
    for nom, champ in (
        ("D2", "negations"), ("D2", "double_negations"),
        ("D3", "quantites"), ("D6", "conditions"),
        ("D5", "references"), ("D7", "comparaisons"),
        ("D7", "interrogations"),
    ):
        if champ not in attendu or champ in {"negations", "double_negations",
                                             "quantites", "conditions", "references",
                                             "comparaisons", "interrogations"}:
            attendu[champ].extend(dimensions.get(nom, {}).get(champ, []))
    attendu["entites_presentes"] = [
        e for nom in ("D1", "D3", "D4", "D5", "D6", "D7")
        for e in dimensions.get(nom, {}).get("entites_presentes", [])
    ]
    attendu["incertitudes_origine"] = dimensions.get("D7", {}).get(
        "incertitudes_origine", []
    )
    attendu["inconnu_non_invente"] = dimensions.get("D7", {}).get(
        "inconnu_non_invente", False
    )
    attendu["agent_inconnu_non_invente"] = any(
        ev.get("agent_inconnu_non_invente") is True
        for nom in ("D1", "D4") for ev in dimensions.get(nom, {}).get("evenements", [])
    )
    attendu["aucune_causalite"] = dimensions.get("D6", {}).get(
        "aucune_causalite", False
    )
    return attendu


def _scorer_rep(rep: dict, surface: str, dimensions: dict,
                valideur: ValideurSemantique, comparateur: ComparateurD3) -> dict:
    structure = valideur.valider(rep)
    structure_ok = structure.get("ok") is True
    resultats = {}
    if not structure_ok:
        for nom in dimensions:
            resultats[nom] = {
                "ok": False, "divergences": ["REP_STRUCTURE_INVALIDE"],
                "details": dimensions[nom],
            }
        return {
            "structure_valid": False,
            "structure_errors": structure.get("erreurs", []),
            "dimensions": resultats,
            "inventions": {"ok": False, "divergences": ["REP_STRUCTURE_INVALIDE"]},
            "fully_correct": False,
            "notes": ["REP rejetée par le validateur V61."],
        }

    for nom, attendu in dimensions.items():
        try:
            resultats[nom] = valideur.comparer_dimension(attendu, rep, nom)
        except (KeyError, TypeError, ValueError) as exc:
            resultats[nom] = {
                "ok": False,
                "divergences": ["comparateur_exception:" + str(exc)],
                "details": attendu,
            }

    att_d3 = _attendu_comparateur_d3(surface, dimensions)
    try:
        dims_d3, notes_d3 = comparateur.dims(rep, att_d3)
        inventions_ok = dims_d3.get("inventions") is True
        unknowns_ok = dims_d3.get("inconnus_signalés", True) is True
        inventions = {
            "ok": inventions_ok,
            "divergences": [] if inventions_ok else [
                notes_d3.get("inventions", "contenu_non_ancre_dans_source")
            ],
        }
        unknowns = {
            "ok": unknowns_ok,
            "divergences": [] if unknowns_ok else [
                notes_d3.get("inconnus_signalés", "inconnu_non_signale")
            ],
        }
    except (KeyError, TypeError, ValueError) as exc:
        inventions = {"ok": False, "divergences": ["controle_inventions_exception:" + str(exc)]}
        unknowns = {"ok": False, "divergences": ["controle_inconnus_exception:" + str(exc)]}
        notes_d3 = {"controle": str(exc)}

    fully_correct = (
        all(item.get("ok") is True for item in resultats.values())
        and inventions["ok"]
    )
    return {
        "structure_valid": True,
        "structure_errors": [],
        "dimensions": resultats,
        "inventions": inventions,
        "unknowns": unknowns,
        "fully_correct": fully_correct,
        "legacy_comparator_notes": notes_d3,
    }


def evaluer_systeme(cas: list[dict], references: list[dict],
                    predictions: list[dict], system_id: str) -> dict:
    """Score les REPs après prédiction ; n'expose jamais les références au moteur."""
    if not isinstance(system_id, str) or not system_id.strip():
        raise ErreurP117("system_id_non_vide_requis")
    cases = _valider_cas(cas)
    refs = _valider_references(references, set(cases))
    preds = _valider_predictions(predictions, set(cases))
    valideur = ValideurSemantique()
    comparateur = ComparateurD3({})
    dimension_totals: dict[str, dict[str, int]] = {}
    cases_detail, categories = {}, {}
    expected_rep = predicted_rep = correct_abstentions = false_abstentions = false_assertions = 0
    fully_correct_reps = structure_valid_count = invention_free_count = 0

    for cid in sorted(cases):
        case, expected, pred = cases[cid], refs[cid], preds[cid]
        expected_abstain, predicted_abstain = expected["abstain"], pred["abstain"]
        cat = case["category"]
        cat_stats = categories.setdefault(cat, {
            "total": 0, "expected_reps": 0, "predicted_reps": 0,
            "fully_correct_reps": 0, "correct_abstentions": 0,
            "false_abstentions": 0, "false_assertions": 0,
        })
        cat_stats["total"] += 1

        detail = {
            "case_id": cid, "partition": case["partition"], "category": cat,
            "expected_abstain": expected_abstain,
            "predicted_abstain": predicted_abstain,
        }
        if expected_abstain:
            if predicted_abstain:
                correct_abstentions += 1
                cat_stats["correct_abstentions"] += 1
                detail.update({"status": "CORRECT_ABSTENTION", "case_correct": True})
            else:
                false_assertions += 1
                cat_stats["false_assertions"] += 1
                detail.update({
                    "status": "FALSE_ASSERTION_ON_ABSTENTION_CASE",
                    "case_correct": False,
                    "inventions": {"ok": False, "divergences": ["abstention_attendue"]},
                })
            cases_detail[cid] = detail
            continue

        expected_rep += 1
        cat_stats["expected_reps"] += 1
        for nom in expected["dimensions"]:
            dimension_totals.setdefault(nom, {"total": 0, "passed": 0})
            dimension_totals[nom]["total"] += 1

        if predicted_abstain:
            false_abstentions += 1
            cat_stats["false_abstentions"] += 1
            resultats = {
                nom: {"ok": False, "divergences": ["ABSTENTION_SUR_SENS_DETERMINE"]}
                for nom in expected["dimensions"]
            }
            for nom in resultats:
                detail.setdefault("dimensions", {})[nom] = resultats[nom]
            dimension_totals.setdefault("inventions", {"total": 0, "passed": 0})
            detail.update({
                "status": "FALSE_ABSTENTION",
                "structure_valid": None,
                "inventions": {"ok": None, "divergences": ["aucune_REP_emise"]},
                "fully_correct": False, "case_correct": False,
            })
            cases_detail[cid] = detail
            continue

        predicted_rep += 1
        cat_stats["predicted_reps"] += 1
        result = _scorer_rep(
            pred["prediction"], case["input"], expected["dimensions"],
            valideur, comparateur
        )
        detail.update(result)
        for nom, verdict in result["dimensions"].items():
            dimension_totals[nom]["passed"] += int(verdict.get("ok") is True)
            detail.setdefault("dimensions", {})[nom] = verdict
        dimension_totals.setdefault("inventions", {"total": 0, "passed": 0})
        dimension_totals["inventions"]["total"] += 1
        dimension_totals["inventions"]["passed"] += int(result["inventions"]["ok"])
        dimension_totals.setdefault("unknowns", {"total": 0, "passed": 0})
        dimension_totals["unknowns"]["total"] += 1
        dimension_totals["unknowns"]["passed"] += int(result.get("unknowns", {}).get("ok") is True)
        if result["structure_valid"]:
            structure_valid_count += 1
        if result["inventions"]["ok"]:
            invention_free_count += 1
        if result["fully_correct"]:
            fully_correct_reps += 1
            cat_stats["fully_correct_reps"] += 1
            detail["status"] = "REP_FULLY_CORRECT_BY_DECLARED_DIMENSIONS"
            detail["case_correct"] = True
        else:
            detail["status"] = "REP_HAS_DIMENSIONAL_DIVERGENCES"
            detail["case_correct"] = False
        cases_detail[cid] = detail

    total = len(cases)
    strict_correct = fully_correct_reps + correct_abstentions
    dim_metrics = {}
    for nom, count in sorted(dimension_totals.items()):
        dim_metrics[nom] = {
            **count,
            "accuracy": count["passed"] / count["total"] if count["total"] else 0.0,
            "denominator_note": (
                "cas dont la référence exige cette dimension et où une REP a été émise"
                if nom in {"inventions", "unknowns"}
                else "cas dont la référence contient ce critère"
            ),
        }
    for cat, s in categories.items():
        s["strict_accuracy"] = (
            (s["fully_correct_reps"] + s["correct_abstentions"]) / s["total"]
            if s["total"] else 0.0
        )
        s["rep_accuracy"] = (
            s["fully_correct_reps"] / s["expected_reps"]
            if s["expected_reps"] else 0.0
        )
        s["coverage_expected_reps"] = (
            s["predicted_reps"] / s["expected_reps"]
            if s["expected_reps"] else 0.0
        )
    return {
        "schema": SCHEMA, "system_id": system_id,
        "metrics": {
            "total_cases": total,
            "expected_rep_cases": expected_rep,
            "predicted_rep_cases": predicted_rep,
            "expected_abstentions": total - expected_rep,
            "correct_abstentions": correct_abstentions,
            "false_abstentions": false_abstentions,
            "false_assertions": false_assertions,
            "fully_correct_reps": fully_correct_reps,
            "strict_correct_cases": strict_correct,
            "strict_accuracy_all_cases": strict_correct / total if total else 0.0,
            "semantic_accuracy_expected_rep_cases": (
                fully_correct_reps / expected_rep if expected_rep else 0.0
            ),
            "coverage_on_expected_rep_cases": (
                predicted_rep / expected_rep if expected_rep else 0.0
            ),
            "structure_valid_reps": structure_valid_count,
            "invention_free_reps": invention_free_count,
        },
        "dimension_metrics": dim_metrics,
        "by_category": categories,
        "cases": cases_detail,
        "limits": [
            "D1-D7 réutilisent le comparateur V61 existant ; leur grille et ses limites doivent être relues avant une VAL externe.",
            "Le contrôle d'inventions réutilise le scanner D3, heuristique et signalable ; tout drapeau exige une revue indépendante.",
            "Une REP structurellement valide n'est pas nécessairement sémantiquement correcte.",
            "Les dimensions absentes des références ne sont pas notées ; les dénominateurs sont affichés séparément.",
            "Les cas multi-phrases (prediction=list) ne sont pas pris en charge par ce scorer mono-REP.",
            "La phrase source est utilisée par le scorer après prédiction pour vérifier l'ancrage textuel ; elle ne doit jamais être transmise avec les références au prédicteur.",
        ],
    }


def evaluer_systemes(cas: list[dict], references: list[dict],
                     predictions_par_systeme: dict[str, list[dict]]) -> dict:
    """Évalue plusieurs systèmes sur le même cas/références, puis les compare."""
    if not isinstance(predictions_par_systeme, dict) or len(predictions_par_systeme) < 2:
        raise ErreurP117("au_moins_deux_systemes_requis")
    reports = {
        nom: evaluer_systeme(cas, references, sorties, nom)
        for nom, sorties in sorted(predictions_par_systeme.items())
    }
    case_correct = {
        nom: {cid: detail["case_correct"] for cid, detail in report["cases"].items()}
        for nom, report in reports.items()
    }
    names = sorted(reports)
    paired = {}
    for i, left in enumerate(names):
        for right in names[i + 1:]:
            left_only = sum(case_correct[left][cid] and not case_correct[right][cid]
                            for cid in case_correct[left])
            right_only = sum(case_correct[right][cid] and not case_correct[left][cid]
                             for cid in case_correct[left])
            total = len(case_correct[left])
            paired[left + "_vs_" + right] = {
                "same_case_ids": True,
                "n_cases": total,
                "left_only_correct": left_only,
                "right_only_correct": right_only,
                "difference_strict_accuracy_left_minus_right": (
                    (left_only - right_only) / total if total else 0.0
                ),
                "discordant_cases": left_only + right_only,
                "interpretation": "comparaison descriptive appariée ; aucune causalité n'est inférée",
            }
    return {
        "schema": SCHEMA,
        "systems": reports,
        "paired_comparisons": paired,
        "protocol": {
            "same_cases_for_all_systems": True,
            "same_references_for_all_systems": True,
            "references_not_passed_to_predictors": True,
        },
    }
