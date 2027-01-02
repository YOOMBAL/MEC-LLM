# -*- coding: utf-8 -*-
"""D5-P118 — exécution appariée M/A, scellement des sorties, puis scoring P117.

Le prédicteur M/A ne reçoit que case_id, input et partition. Les références ne
sont ouvertes qu'après persistance et hachage des deux jeux de prédictions.
Ce lanceur ne désactive pas à lui seul le réseau ni ne constitue un bac à sable OS.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
M_SCRIPT = ROOT / "RECHERCHE_D" / "d5_p115" / "adaptateur_mec_v61.py"
A_SCRIPT = ROOT / "RECHERCHE_D" / "d5_p116" / "adaptateur_ablation_morphologie_v61.py"
P117_DIR = ROOT / "RECHERCHE_D" / "d5_p117"
P119_DIR = ROOT / "RECHERCHE_D" / "d5_p119"
P120_DIR = ROOT / "RECHERCHE_D" / "d5_p120"
P121_DIR = ROOT / "RECHERCHE_D" / "d5_p121"
P122_DIR = ROOT / "RECHERCHE_D" / "d5_p122"
for _directory in (P117_DIR, P119_DIR, P120_DIR, P121_DIR, P122_DIR):
    if str(_directory) not in sys.path:
        sys.path.insert(0, str(_directory))
from evaluateur_dimensions_rep import ErreurP117, evaluer_systemes  # noqa: E402
from analyseur_statistique_m_a import ErreurP119, analyser_statistique_m_a  # noqa: E402
from analyseur_bootstrap_documents import ErreurP120, analyser_bootstrap_documents  # noqa: E402
from verifier_provenance_campagne import ErreurP121, verifier_fichier_cas  # noqa: E402
from lanceur_bwrap import ErreurP122, construire_commande_bwrap  # noqa: E402

SCHEMA = "MEC-LLM-D5-P118-v1"
PARTITIONS = {"DEV", "VALIDATION", "TEST", "VAL-AVEUGLE"}


class ErreurP118(ValueError):
    """Erreur d'entrée, d'exécution ou d'intégrité du lanceur M/A."""


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _json(data: bytes, source: str) -> Any:
    try:
        return json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ErreurP118(source + "_json_utf8_invalide") from exc


def _lire_jsonl(path: Path, source: str) -> tuple[list[dict], bytes]:
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise ErreurP118(source + "_lecture_impossible:" + str(exc)) from exc
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ErreurP118(source + "_utf8_invalide") from exc
    rows = []
    for n, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            raise ErreurP118(f"{source}_ligne_vide:{n}")
        value = _json(line.encode("utf-8"), f"{source}_ligne_{n}")
        if not isinstance(value, dict):
            raise ErreurP118(f"{source}_objet_requis:{n}")
        rows.append(value)
    if not rows:
        raise ErreurP118(source + "_non_vide_requis")
    return rows, raw


def _valider_cas(rows: list[dict]) -> list[dict]:
    allowed = {"case_id", "input", "partition", "category", "document_id"}
    ids = set()
    result = []
    for item in rows:
        if set(item) - allowed:
            raise ErreurP118("cas_champ_non_autorise_ou_reference_detectee")
        cid, surface, partition, category = (
            item.get("case_id"), item.get("input"),
            item.get("partition"), item.get("category")
        )
        if not isinstance(cid, str) or not cid.strip() or cid in ids:
            raise ErreurP118("case_id_absent_ou_duplique")
        if not isinstance(surface, str) or not surface.strip():
            raise ErreurP118("input_surface_non_vide_requise")
        if not isinstance(partition, str) or partition not in PARTITIONS:
            raise ErreurP118("partition_non_autorisee")
        if not isinstance(category, str) or not category.strip():
            raise ErreurP118("category_non_vide_requise")
        ids.add(cid)
        output_case = {
            "case_id": cid,
            "input": surface,
            "partition": partition,
            "category": category,
        }
        if "document_id" in item:
            document_id = item["document_id"]
            if not isinstance(document_id, str) or not document_id.strip():
                raise ErreurP118("document_id_si_fourni_doit_etre_un_texte_non_vide")
            output_case["document_id"] = document_id.strip()
        result.append(output_case)
    return result


def _payload_adaptateur(cases: list[dict]) -> bytes:
    """Enlève la catégorie d'évaluation ; le prédicteur ne reçoit pas les labels."""
    lines = []
    for item in cases:
        payload = {
            "case_id": item["case_id"],
            "input": item["input"],
            "partition": item["partition"],
        }
        lines.append(json.dumps(payload, ensure_ascii=False, sort_keys=True))
    return ("\n".join(lines) + "\n").encode("utf-8")


def _executer_adaptateur(script: Path, system_id: str, payload: bytes,
                         workdir: Path, timeout_seconds: int, require_os_sandbox: bool = False) -> tuple[list[dict], dict, bytes]:
    if not script.is_file():
        raise ErreurP118("adaptateur_introuvable:" + str(script))
    script_bytes = script.read_bytes()
    # Environnement réduit mais non sandboxé ; les processus ne reçoivent pas
    # de chemin vers le fichier de références.
    env = {
        "PATH": os.environ.get("PATH", ""),
        "PYTHONIOENCODING": "utf-8",
        "PYTHONHASHSEED": "0",
    }
    command = [sys.executable, str(script)]
    if require_os_sandbox:
        try:
            command = construire_commande_bwrap(script, workdir, sys.executable, env["PATH"])
        except ErreurP122 as exc:
            raise ErreurP118("sandbox_systeme_requis_indisponible:" + str(exc)) from exc
    start = time.perf_counter()
    try:
        process = subprocess.run(
            command,
            input=payload,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=str(workdir),
            env=env,
            timeout=timeout_seconds,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise ErreurP118("timeout_adaptateur_" + system_id) from exc
    duration = time.perf_counter() - start
    if process.returncode != 0:
        stderr = process.stderr.decode("utf-8", errors="replace")[-2000:]
        raise ErreurP118(
            f"adaptateur_{system_id}_code_{process.returncode}:{stderr}"
        )
    try:
        text = process.stdout.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ErreurP118("sortie_" + system_id + "_utf8_invalide") from exc
    predictions = []
    for n, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            raise ErreurP118(f"sortie_{system_id}_ligne_vide:{n}")
        row = _json(line.encode("utf-8"), f"sortie_{system_id}_ligne_{n}")
        if not isinstance(row, dict):
            raise ErreurP118("sortie_" + system_id + "_objet_requis")
        predictions.append(row)
    if not predictions:
        raise ErreurP118("sortie_" + system_id + "_vide")
    report = {
        "system_id": system_id,
        "script_path": str(script.relative_to(ROOT)),
        "script_sha256": _sha(script_bytes),
        "return_code": process.returncode,
        "duration_seconds": round(duration, 6),
        "stdout_sha256": _sha(process.stdout),
        "stderr_sha256": _sha(process.stderr),
        "stderr_bytes": len(process.stderr),
        "prediction_count": len(predictions),
    }
    return predictions, report, process.stdout


def _ecrire_json(path: Path, value: Any) -> str:
    raw = (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    path.write_bytes(raw)
    return _sha(raw)


def executer_comparaison_m_a(cases_path, references_path, output_dir,
                             timeout_seconds: int = 90, provenance_registry_path=None,
                             require_os_sandbox: bool = False) -> dict:
    cases_path = Path(cases_path)
    references_path = Path(references_path)
    output_dir = Path(output_dir)
    if cases_path.resolve() == references_path.resolve():
        raise ErreurP118("fichier_cas_et_references_doit_etre_distinct")
    if type(timeout_seconds) is not int or not 1 <= timeout_seconds <= 600:
        raise ErreurP118("timeout_doit_etre_entre_1_et_600_secondes")
    if output_dir.resolve() in {cases_path.resolve(), references_path.resolve()}:
        raise ErreurP118("dossier_sortie_ne_doit_pas_etre_un_fichier_entree")

    case_rows, case_bytes = _lire_jsonl(cases_path, "cases")
    cases = _valider_cas(case_rows)
    payload = _payload_adaptateur(cases)
    provenance_report = None
    provenance_file_hash = None
    if provenance_registry_path is not None:
        try:
            provenance_report, provenance_file_hash = verifier_fichier_cas(cases, provenance_registry_path)
        except (ErreurP121, OSError, TypeError, ValueError) as exc:
            raise ErreurP118("provenance_P121_refusee:" + str(exc)) from exc
    output_dir.mkdir(parents=True, exist_ok=True)

    # Les deux adaptateurs tournent dans des répertoires temporaires distincts.
    # Aucune référence n'est lue, ni son chemin transmis aux processus.
    with tempfile.TemporaryDirectory(prefix="mec_p118_") as temp:
        temp_root = Path(temp)
        work_m = temp_root / "M"
        work_a = temp_root / "A"
        work_m.mkdir()
        work_a.mkdir()
        pred_m, run_m, bytes_m = _executer_adaptateur(
            M_SCRIPT, "M", payload, work_m, timeout_seconds, require_os_sandbox
        )
        path_m = output_dir / "predictions_M.jsonl"
        path_m.write_bytes(bytes_m)
        hash_m = _sha(path_m.read_bytes())

        pred_a, run_a, bytes_a = _executer_adaptateur(
            A_SCRIPT, "A", payload, work_a, timeout_seconds, require_os_sandbox
        )
        path_a = output_dir / "predictions_A.jsonl"
        path_a.write_bytes(bytes_a)
        hash_a = _sha(path_a.read_bytes())

    # Les deux prédictions sont scellées sur disque avant la première ouverture
    # du fichier des références.
    references, reference_bytes = _lire_jsonl(references_path, "references")
    try:
        # document_id reste une métadonnée de scorer : P117 ne reçoit que son
        # schéma de cas strict, tandis que P120 reçoit le mapping cas/document.
        cases_for_scoring = [
            {key: item[key] for key in ("case_id", "input", "partition", "category")}
            for item in cases
        ]
        report = evaluer_systemes(
            cases_for_scoring,
            references,
            {"M": pred_m, "A": pred_a},
        )
    except (ErreurP117, TypeError, ValueError, KeyError) as exc:
        raise ErreurP118("scoring_dimensionnel_refuse:" + str(exc)) from exc

    try:
        statistical_report = analyser_statistique_m_a(report)
    except (ErreurP119, TypeError, ValueError, KeyError) as exc:
        raise ErreurP118("analyse_statistique_P119_refusee:" + str(exc)) from exc

    document_by_case = {
        item["case_id"]: item["document_id"]
        for item in cases if "document_id" in item
    }
    try:
        cluster_report = analyser_bootstrap_documents(
            report, document_by_case if document_by_case else None
        )
    except (ErreurP120, TypeError, ValueError, KeyError) as exc:
        raise ErreurP118("bootstrap_documentaire_P120_refuse:" + str(exc)) from exc

    report_hash = _ecrire_json(output_dir / "rapport_dimensionnel_M_A.json", report)
    statistical_hash = _ecrire_json(
        output_dir / "analyse_statistique_M_A.json", statistical_report
    )
    cluster_hash = _ecrire_json(
        output_dir / "bootstrap_documentaire_M_A.json", cluster_report
    )
    manifest = {
        "schema": SCHEMA,
        "systems": {"M": run_m, "A": run_a},
        "inputs_sha256": {
            "cases": _sha(case_bytes),
            "references": _sha(reference_bytes),
            "payload_transmis_aux_predictors": _sha(payload),
        },
        "predictions_sha256": {"M": hash_m, "A": hash_a},
        "provenance_P121": provenance_report or {"status": "NOT_PROVIDED"},
        "provenance_registry_file_sha256": provenance_file_hash,
        "outputs_sha256": {
            "rapport_dimensionnel_M_A": report_hash,
            "analyse_statistique_M_A": statistical_hash,
            "bootstrap_documentaire_M_A": cluster_hash,
        },
        "execution_order": [
            "lecture_cases_sans_references",
            "execution_M_sur_cases_seules",
            "persistance_et_hashage_predictions_M",
            "execution_A_sur_cases_seules",
            "persistance_et_hashage_predictions_A",
            "premiere_lecture_du_fichier_references",
            "scoring_dimensionnel_P117",
            "analyse_statistique_appariee_P119",
            "bootstrap_par_document_P120",
            "ecriture_rapports_dimensionnel_statistique_et_cluster",
        ],
        "isolation": {
            "separate_subprocesses": True,
            "separate_temporary_workdirs": True,
            "references_path_passed_to_predictors": False,
            "network_namespace_unshared_by_bwrap": bool(require_os_sandbox),
            "sandbox_command_completed": bool(require_os_sandbox),
            "security_proof": False,
            "sandbox_backend": "bubblewrap" if require_os_sandbox else None,
            "qualification": (
                "Les deux adaptateurs ont terminé via bubblewrap avec racine tmpfs minimale ; cela ne constitue pas une preuve formelle de sécurité."
                if require_os_sandbox else
                "Sous-processus uniquement ; réseau non désactivé."
            ),
        },
        "claims": {
            "same_cases_for_M_and_A": True,
            "references_read_after_both_prediction_files_written": True,
            "independent_val_proven": False,
            "scientific_generalisation_proven": False,
        },
    }
    manifest_hash = _ecrire_json(output_dir / "manifest_comparaison_M_A.json", manifest)
    return {
        "report": report,
        "statistical_report": statistical_report,
        "cluster_report": cluster_report,
        "manifest": manifest,
        "manifest_sha256": manifest_hash,
        "output_dir": str(output_dir),
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Exécuter M et A sur le même lot, puis scorer D1-D7."
    )
    parser.add_argument("--cases", required=True)
    parser.add_argument("--references", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--timeout-seconds", type=int, default=90)
    parser.add_argument("--provenance-registry", default=None)
    parser.add_argument("--require-os-sandbox", action="store_true")
    args = parser.parse_args(argv)
    try:
        result = executer_comparaison_m_a(
            args.cases, args.references, args.output_dir, args.timeout_seconds,
            args.provenance_registry, args.require_os_sandbox
        )
    except (OSError, ErreurP118, ValueError, TypeError, KeyError) as exc:
        print("ERREUR P118 : " + str(exc), file=sys.stderr)
        return 2
    print(json.dumps({
        "output_dir": result["output_dir"],
        "systems": ["M", "A"],
        "report": "rapport_dimensionnel_M_A.json",
        "manifest": "manifest_comparaison_M_A.json",
        "statistical_report": "analyse_statistique_M_A.json",
        "cluster_bootstrap": "bootstrap_documentaire_M_A.json",
        "provenance_P121": result["manifest"]["provenance_P121"]["status"],
        "strict_accuracy": {
            name: report["metrics"]["strict_accuracy_all_cases"]
            for name, report in result["report"]["systems"].items()
        },
    }, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
