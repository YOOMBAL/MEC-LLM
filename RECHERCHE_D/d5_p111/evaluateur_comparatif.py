# -*- coding: utf-8 -*-
"""P111: evaluation comparative des baselines, avec séparation prédiction/références."""
from __future__ import annotations
from pathlib import Path
import sys

_D = Path(__file__).resolve().parents[1] / "d5_p109"
if str(_D) not in sys.path:
    sys.path.insert(0, str(_D))
import adaptateurs_baselines as p109

SCHEMA = "MEC-LLM-D5-P111-v1"
class ErreurP111(ValueError):
    pass

def _text(v, field):
    if not isinstance(v, str) or not v.strip():
        raise ErreurP111(field + "_non_vide_requis")
    return v.strip()

def _cases(cases):
    if not isinstance(cases, list) or any(not isinstance(x, dict) or set(x) != {"case_id", "input"} for x in cases):
        raise ErreurP111("cas_schema_top_level_invalide")
    try:
        return {x["case_id"]: x for x in p109.valider_cas(cases)}
    except (TypeError, ValueError) as exc:
        raise ErreurP111("cas_invalides:" + str(exc)) from exc

def _refs(refs):
    if not isinstance(refs, dict) or not refs:
        raise ErreurP111("references_objet_non_vide_requis")
    return {_text(k, "reference_case_id"): _text(v, "reference_label")
            for k, v in refs.items()}

def _preds(predictions):
    if not isinstance(predictions, list) or not predictions:
        raise ErreurP111("predictions_liste_non_vide_requise")
    out = {}
    for p in predictions:
        if not isinstance(p, dict) or set(p) != p109.CHAMPS_SORTIE:
            raise ErreurP111("prediction_schema_invalide")
        cid = _text(p["case_id"], "prediction_case_id")
        if cid in out:
            raise ErreurP111("prediction_case_id_duplique")
        if type(p["abstain"]) is not bool:
            raise ErreurP111("abstain_booleen_requis")
        if p["abstain"]:
            if p["prediction"] is not None:
                raise ErreurP111("abstention_doit_avoir_prediction_null")
        else:
            _text(p["prediction"], "prediction_label")
        for key in ("rule_ids", "evidence_ids"):
            if not isinstance(p[key], list) or any(not isinstance(x, str) or not x.strip() for x in p[key]):
                raise ErreurP111(key + "_liste_de_textes_requise")
        out[cid] = p
    return out

def evaluer_systeme(cas_evaluation, references, predictions, partition, cas_train=None):
    """Évalue des prédictions déjà produites. Références interdites à TRAIN."""
    if partition not in {"VALIDATION", "TEST"}:
        raise ErreurP111("partition_doit_etre_VALIDATION_ou_TEST")
    cases, refs, preds = _cases(cas_evaluation), _refs(references), _preds(predictions)
    ids = set(cases)
    if set(refs) != ids:
        raise ErreurP111("ids_references_differents_des_cas")
    if set(preds) != ids:
        raise ErreurP111("ids_predictions_differents_des_cas")
    train_keys = set()
    if cas_train is not None:
        train_keys = {x["features"].get("lexical_key") for x in _cases(cas_train).values()
                      if isinstance(x["features"].get("lexical_key"), str)}
    labels = sorted(set(refs.values()) | {p["prediction"] for p in preds.values() if not p["abstain"]})
    matrix = {actual: {guess: 0 for guess in labels} for actual in labels}
    per_label = {label: {"total": 0, "correct": 0, "incorrect": 0, "abstentions": 0}
                 for label in sorted(set(refs.values()))}
    errors, novel = [], []
    covered = correct = abstentions = 0
    for cid in sorted(ids):
        actual, pred = refs[cid], preds[cid]
        stats = per_label[actual]
        stats["total"] += 1
        if pred["abstain"]:
            abstentions += 1
            stats["abstentions"] += 1
            errors.append({"case_id": cid, "reference": actual, "prediction": None, "status": "ABSTENTION"})
        else:
            covered += 1
            guess = pred["prediction"]
            matrix[actual][guess] += 1
            if guess == actual:
                correct += 1
                stats["correct"] += 1
            else:
                stats["incorrect"] += 1
                errors.append({"case_id": cid, "reference": actual, "prediction": guess, "status": "ERROR"})
        key = cases[cid]["features"].get("lexical_key")
        if isinstance(key, str) and key not in train_keys:
            novel.append(cid)
    novel_covered = sum(not preds[c]["abstain"] for c in novel)
    novel_correct = sum(not preds[c]["abstain"] and preds[c]["prediction"] == refs[c] for c in novel)
    total = len(ids)
    return {
        "schema": SCHEMA, "partition": partition,
        "denominators": {"coverage": "covered / total",
            "accuracy_covered": "correct / covered",
            "accuracy_all": "correct / total; abstentions are not correct",
            "accuracy_novel_covered": "correct_novel / covered_novel"},
        "metrics": {"total": total, "covered": covered, "abstentions": abstentions,
            "correct": correct, "incorrect": covered-correct,
            "coverage": covered/total if total else 0.0,
            "accuracy_covered": correct/covered if covered else 0.0,
            "accuracy_all": correct/total if total else 0.0},
        "novelty_exact_lexical_key": {"total_novel": len(novel),
            "covered_novel": novel_covered, "correct_novel": novel_correct,
            "accuracy_covered_novel": novel_correct/novel_covered if novel_covered else 0.0,
            "case_ids": novel,
            "interpretation": "Nouveauté lexicale exacte par rapport à TRAIN ; pas une preuve de généralisation grammaticale."},
        "per_label": per_label, "confusion_matrix": matrix,
        "errors_and_abstentions": errors,
        "limits": ["Les références doivent rester hors du processus de prédiction.",
            "P111 ne peut pas prouver qu'un adaptateur externe n'a jamais vu les références.",
            "Une clé lexicale inédite ne prouve ni compréhension ni généralisation grammaticale."]
    }

def comparer_systemes(cas_evaluation, references, predictions_par_systeme, partition, cas_train=None):
    if not isinstance(predictions_par_systeme, dict) or not predictions_par_systeme:
        raise ErreurP111("predictions_par_systeme_non_vide_requis")
    reports = {name: evaluer_systeme(cas_evaluation, references, pred, partition, cas_train)
               for name, pred in sorted(predictions_par_systeme.items())}
    return {"schema": SCHEMA, "partition": partition, "systems": reports,
            "comparability": {"same_case_ids": True, "same_reference_mapping": True},
            "warning": "B2 doit être gelé avant l'évaluation ; ses motifs sont fournis explicitement."}
