# -*- coding: utf-8 -*-
"""D5-P56 — scoring exact des prédictions après scellement.

Le programme est séparé du prédicteur : il ne doit être lancé qu'après que
toutes les sorties de tous les systèmes ont été écrites et hachées.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

from verifier_paquet_val import (
    ErreurPaquetVAL,
    _lire_jsonl,
    verifier_paquet,
)


class ErreurScoringVAL(ValueError):
    """Prédictions ou références incompatibles avec le contrat D5-P56."""


def _canonique(valeur: Any) -> str:
    return json.dumps(
        valeur, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )


def _sha256(chemin: Path) -> str:
    h = hashlib.sha256()
    with chemin.open("rb") as flux:
        for bloc in iter(lambda: flux.read(1024 * 1024), b""):
            h.update(bloc)
    return h.hexdigest()


def calculer_metriques(cas: list[dict[str, Any]],
                       references: list[dict[str, Any]],
                       predictions: list[dict[str, Any]]) -> dict[str, Any]:
    """Calcule des métriques exactes, sans inférer de sémantique aux labels."""
    par_id = {x["case_id"]: x for x in cas}
    refs = {x["case_id"]: x["expected"] for x in references}
    preds = {x["case_id"]: x for x in predictions}

    if len(refs) != len(references) or len(preds) != len(predictions):
        raise ErreurScoringVAL("Identifiant dupliqué dans références ou prédictions.")
    if set(par_id) != set(refs):
        raise ErreurScoringVAL("Les identifiants des références ne couvrent pas les cas.")
    if set(par_id) != set(preds):
        raise ErreurScoringVAL("Prédictions manquantes ou identifiants surnuméraires.")

    for item in predictions:
        if not isinstance(item.get("abstain"), bool):
            raise ErreurScoringVAL("abstain doit être un booléen.")
        if "prediction" not in item:
            raise ErreurScoringVAL("Champ prediction absent.")
        if not isinstance(item.get("rule_ids", []), list):
            raise ErreurScoringVAL("rule_ids doit être une liste.")
        if not isinstance(item.get("evidence_ids", []), list):
            raise ErreurScoringVAL("evidence_ids doit être une liste.")
    for ref in references:
        expected = ref["expected"]
        if not isinstance(expected, dict) or not {
            "prediction", "abstain"
        }.issubset(expected):
            raise ErreurScoringVAL(
                "Chaque expected doit contenir prediction et abstain."
            )
        if not isinstance(expected["abstain"], bool):
            raise ErreurScoringVAL("expected.abstain doit être un booléen.")

    def vide() -> dict[str, int]:
        return {
            "total": 0, "exact_matches": 0, "abstentions": 0,
            "false_assertions": 0, "expected_abstentions": 0,
            "non_abstained_exact_matches": 0, "traceable_predictions": 0,
        }

    totaux: dict[str, Any] = {"global": vide()}
    for case in cas:
        partition = case["partition"]
        totaux.setdefault(partition, vide())
        attendu = refs[case["case_id"]]
        obtenu = preds[case["case_id"]]
        cibles = [totaux["global"], totaux[partition]]
        exact = (
            obtenu["abstain"] == attendu["abstain"]
            and _canonique(obtenu["prediction"]) == _canonique(attendu["prediction"])
        )
        for stats in cibles:
            stats["total"] += 1
            stats["exact_matches"] += int(exact)
            stats["non_abstained_exact_matches"] += int(exact and not obtenu["abstain"])
            stats["abstentions"] += int(obtenu["abstain"])
            if attendu["abstain"]:
                stats["expected_abstentions"] += 1
                stats["false_assertions"] += int(not obtenu["abstain"])
            if (
                not obtenu["abstain"]
                and obtenu.get("rule_ids")
                and obtenu.get("evidence_ids")
            ):
                stats["traceable_predictions"] += 1

    def finaliser(stats: dict[str, int]) -> dict[str, Any]:
        n = stats["total"]
        couverts = n - stats["abstentions"]
        attendus_abstention = stats["expected_abstentions"]
        return {
            **stats,
            "exact_accuracy": stats["exact_matches"] / n if n else None,
            "abstention_rate": stats["abstentions"] / n if n else None,
            "coverage": couverts / n if n else None,
            "selective_exact_accuracy": (
                stats["non_abstained_exact_matches"] / couverts
                if couverts else None
            ),
            "false_assertion_rate": (
                stats["false_assertions"] / attendus_abstention
                if attendus_abstention else None
            ),
            "traceability_rate": (
                stats["traceable_predictions"] / couverts if couverts else None
            ),
        }

    return {nom: finaliser(stats) for nom, stats in totaux.items()}


def evaluer(package: str | Path, frozen_commit: str,
            predictions_path: str | Path, system_id: str) -> dict[str, Any]:
    racine = Path(package)
    pred_path = Path(predictions_path)
    if not pred_path.is_file() or pred_path.is_symlink():
        raise ErreurScoringVAL("Le fichier de prédictions doit être un fichier réel.")
    if not isinstance(system_id, str) or not system_id.strip():
        raise ErreurScoringVAL("system_id doit être un texte non vide.")

    integrite = verifier_paquet(racine, frozen_commit, strict=True)
    manifeste = json.loads((racine / "manifest.json").read_text(encoding="utf-8"))
    files = manifeste["files"]
    cases = _lire_jsonl(racine / files["cases"]["path"], "case_id")
    references = _lire_jsonl(racine / files["references"]["path"], "case_id")
    predictions = _lire_jsonl(pred_path, "case_id")

    metriques = calculer_metriques(cases, references, predictions)
    return {
        "schema_version": "d5-p56-score-1",
        "study_id": integrite["study_id"],
        "system_id": system_id,
        "frozen_commit": frozen_commit,
        "case_count": integrite["case_count"],
        "package_integrity": "verified",
        "predictions_sha256": _sha256(pred_path),
        "metrics": metriques,
        "limitations": [
            "Exactitude stricte sur la représentation normalisée fournie.",
            "Aucune précision/rappel/F1 sémantique n'est inférée automatiquement.",
            "Les métriques ne démontrent pas l'indépendance du dépositaire.",
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Score des prédictions D5-P56 après leur scellement."
    )
    parser.add_argument("--package", required=True)
    parser.add_argument("--frozen-commit", required=True)
    parser.add_argument("--predictions", required=True)
    parser.add_argument("--system-id", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    try:
        rapport = evaluer(
            args.package, args.frozen_commit, args.predictions, args.system_id
        )
        sortie = Path(args.output)
        if sortie.exists():
            raise ErreurScoringVAL("Le rapport existe déjà ; aucun écrasement autorisé.")
        sortie.parent.mkdir(parents=True, exist_ok=True)
        temporaire = sortie.with_name(sortie.name + ".tmp")
        temporaire.write_text(
            json.dumps(rapport, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        temporaire.replace(sortie)
    except (ErreurPaquetVAL, ErreurScoringVAL, OSError, UnicodeError) as exc:
        print(f"ERREUR SCORING VAL : {exc}", file=sys.stderr)
        return 2
    print(json.dumps({
        "status": "scored",
        "system_id": rapport["system_id"],
        "case_count": rapport["case_count"],
        "report": str(sortie),
        "predictions_sha256": rapport["predictions_sha256"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
