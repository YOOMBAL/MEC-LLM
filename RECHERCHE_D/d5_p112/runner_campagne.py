# -*- coding: utf-8 -*-
"""D5-P112 — lanceur reproductible avec dévoilement tardif des références."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import sys

_ROOT = Path(__file__).resolve().parents[1]
for _name in ("d5_p109", "d5_p110", "d5_p111", "d5_p113"):
    _path = str(_ROOT / _name)
    if _path not in sys.path:
        sys.path.insert(0, _path)
import adaptateurs_baselines as p109
import extracteur_surface_fr as p110
from evaluateur_comparatif import comparer_systemes
from analyseur_incertitude import analyser_incertitude

SCHEMA = "MEC-LLM-D5-P112-v1"
class ErreurP112(ValueError):
    pass

def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def _lire_jsonl_bytes(data: bytes, source: str) -> list[dict]:
    try:
        texte = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ErreurP112(source + "_utf8_invalide") from exc
    lignes = []
    for numero, ligne in enumerate(texte.splitlines(), 1):
        if not ligne.strip():
            raise ErreurP112(f"{source}_ligne_vide:{numero}")
        try:
            item = json.loads(ligne)
        except json.JSONDecodeError as exc:
            raise ErreurP112(f"{source}_json_invalide:{numero}") from exc
        if not isinstance(item, dict):
            raise ErreurP112(f"{source}_objet_requis:{numero}")
        lignes.append(item)
    if not lignes:
        raise ErreurP112(source + "_non_vide_requis")
    return lignes

def _verifier_schema(items, champs, source):
    ids = set()
    for item in items:
        if set(item) != set(champs):
            raise ErreurP112(source + "_champs_inattendus_ou_manquants")
        cid = item.get("case_id")
        if not isinstance(cid, str) or not cid.strip():
            raise ErreurP112(source + "_case_id_invalide")
        if cid in ids:
            raise ErreurP112(source + "_case_id_duplique")
        ids.add(cid)
    return ids

def _ecrire_json(path: Path, value):
    data = (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    path.write_bytes(data)
    return _sha(data)

def _ecrire_predictions(path: Path, predictions):
    payload = "".join(json.dumps(x, ensure_ascii=False, sort_keys=True) + "\n" for x in predictions)
    data = payload.encode("utf-8")
    path.write_bytes(data)
    return _sha(data)

def executer_campagne(train_path, surfaces_path, references_path, output_dir,
                      partition="VALIDATION", b2_model_path=None):
    """Prédit et persiste d'abord ; ouvre le fichier des références ensuite."""
    train_path, surfaces_path = Path(train_path), Path(surfaces_path)
    references_path, output_dir = Path(references_path), Path(output_dir)
    paths = [p.resolve() for p in (train_path, surfaces_path, references_path)]
    if len(set(paths)) != 3:
        raise ErreurP112("fichiers_train_surfaces_references_doivent_etre_distincts")
    if partition not in {"VALIDATION", "TEST"}:
        raise ErreurP112("partition_doit_etre_VALIDATION_ou_TEST")

    train_bytes = train_path.read_bytes()
    surfaces_bytes = surfaces_path.read_bytes()
    train_rows = _lire_jsonl_bytes(train_bytes, "train")
    surface_rows = _lire_jsonl_bytes(surfaces_bytes, "surfaces")
    _verifier_schema(train_rows, {"case_id", "surface", "label"}, "train")
    _verifier_schema(surface_rows, {"case_id", "surface"}, "surfaces")

    train_cases = p110.construire_lot([
        {"case_id": x["case_id"], "surface": x["surface"]} for x in train_rows
    ])
    eval_cases = p110.construire_lot(surface_rows)
    train_labels = {x["case_id"]: x["label"] for x in train_rows}
    if any(not isinstance(v, str) or not v.strip() for v in train_labels.values()):
        raise ErreurP112("train_label_non_vide_requis")
    lexique = p109.construire_lexique_train(
        p110.construire_exemples_train(train_cases, train_labels)
    )
    b2_model = None
    b2_model_bytes = None
    if b2_model_path is not None:
        b2_path = Path(b2_model_path)
        if b2_path.resolve() in set(paths):
            raise ErreurP112("fichier_modele_b2_doit_etre_distinct_des_entrees")
        b2_model_bytes = b2_path.read_bytes()
        try:
            b2_model = json.loads(b2_model_bytes.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ErreurP112("modele_b2_json_utf8_invalide") from exc

    # Phase aveugle : aucune lecture ni analyse du fichier de références ici.
    predictions = {
        "B0": p109.predire(eval_cases, "B0"),
        "B1": p109.predire(eval_cases, "B1", lexique),
    }
    if b2_model is not None:
        predictions["B2"] = p109.predire(eval_cases, "B2", b2_model)

    output_dir.mkdir(parents=True, exist_ok=True)
    prediction_hashes = {}
    for system, rows in sorted(predictions.items()):
        prediction_hashes[system] = _ecrire_predictions(
            output_dir / f"predictions_{system}.jsonl", rows
        )

    # Dévoilement tardif : le fichier de références n'est lu qu'après la
    # persistance des prédictions de tous les systèmes comparés.
    references_bytes = references_path.read_bytes()
    reference_rows = _lire_jsonl_bytes(references_bytes, "references")
    _verifier_schema(reference_rows, {"case_id", "label"}, "references")
    references = {x["case_id"]: x["label"] for x in reference_rows}
    if any(not isinstance(v, str) or not v.strip() for v in references.values()):
        raise ErreurP112("reference_label_non_vide_requis")

    report = comparer_systemes(eval_cases, references, predictions, partition, train_cases)
    statistical_report = analyser_incertitude(
        eval_cases, references, predictions, partition, train_cases
    )
    report_hash = _ecrire_json(output_dir / "rapport_comparatif.json", report)
    statistical_hash = _ecrire_json(output_dir / "analyse_statistique.json", statistical_report)
    manifest = {
        "schema": SCHEMA,
        "partition": partition,
        "input_sha256": {
            "train": _sha(train_bytes),
            "evaluation_surfaces": _sha(surfaces_bytes),
            "references": _sha(references_bytes),
            "b2_model": _sha(b2_model_bytes) if b2_model_bytes is not None else None,
        },
        "prediction_sha256": prediction_hashes,
        "output_sha256": {
            "rapport_comparatif": report_hash,
            "analyse_statistique": statistical_hash,
        },
        "execution_order": [
            "lecture_train_et_surfaces_sans_references",
            "construction_des_modeles_et_predictions",
            "persistance_et_hashage_des_predictions",
            "lecture_des_references",
            "evaluation_comparative",
        ],
        "claims": {
            "references_read_after_prediction_persistence": True,
            "external_blindness_proven": False,
            "synthetic_or_real_data": "non_déterminé_par_le_lanceur",
        },
    }
    _ecrire_json(output_dir / "manifest_experience.json", manifest)
    return {
        "report": report,
        "statistical_report": statistical_report,
        "manifest": manifest,
        "output_dir": str(output_dir),
    }

def main(argv=None):
    parser = argparse.ArgumentParser(description="Lanceur de campagne D5-P112.")
    parser.add_argument("--train", required=True)
    parser.add_argument("--surfaces", required=True)
    parser.add_argument("--references", required=True)
    parser.add_argument("--partition", choices=["VALIDATION", "TEST"], default="VALIDATION")
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--b2-model")
    args = parser.parse_args(argv)
    try:
        result = executer_campagne(args.train, args.surfaces, args.references,
            args.output_dir, args.partition, args.b2_model)
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError, KeyError) as exc:
        print(f"ERREUR P112 : {exc}", file=sys.stderr)
        return 2
    print(json.dumps({"output_dir": result["output_dir"],
        "systems": sorted(result["report"]["systems"]),
        "manifest": "manifest_experience.json"}, ensure_ascii=False))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
