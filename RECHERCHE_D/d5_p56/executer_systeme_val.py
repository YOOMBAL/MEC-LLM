# -*- coding: utf-8 -*-
"""D5-P56 — exécute un adaptateur sur les seuls cas, jamais sur les références.

Ce lanceur ne constitue pas un bac à sable réseau. Pour une vraie VAL, le
processus doit être exécuté dans une isolation OS/conteneur contrôlée.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Sequence

from verifier_paquet_val import ErreurPaquetVAL, _lire_jsonl, verifier_paquet


class ErreurExecutionVAL(ValueError):
    """Adaptateur ou sortie de prédiction invalide."""


def _sha256_octets(contenu: bytes) -> str:
    return hashlib.sha256(contenu).hexdigest()


def _valider_predictions(contenu: bytes, ids_attendus: set[str]) -> list[dict[str, Any]]:
    try:
        texte = contenu.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ErreurExecutionVAL("La sortie prédictive doit être en UTF-8.") from exc
    lignes = []
    for numero, ligne in enumerate(texte.splitlines(), 1):
        if not ligne.strip():
            raise ErreurExecutionVAL(f"Ligne vide dans les prédictions : {numero}.")
        try:
            item = json.loads(ligne)
        except json.JSONDecodeError as exc:
            raise ErreurExecutionVAL(f"JSONL prédictif invalide à la ligne {numero}.") from exc
        if not isinstance(item, dict):
            raise ErreurExecutionVAL(f"Objet JSON attendu à la ligne {numero}.")
        if not isinstance(item.get("case_id"), str) or not item["case_id"].strip():
            raise ErreurExecutionVAL(f"case_id invalide à la ligne {numero}.")
        if not isinstance(item.get("abstain"), bool) or "prediction" not in item:
            raise ErreurExecutionVAL(f"Contrat de prédiction incomplet à la ligne {numero}.")
        if not isinstance(item.get("rule_ids", []), list):
            raise ErreurExecutionVAL(f"rule_ids doit être une liste à la ligne {numero}.")
        if not isinstance(item.get("evidence_ids", []), list):
            raise ErreurExecutionVAL(f"evidence_ids doit être une liste à la ligne {numero}.")
        lignes.append(item)
    ids = [x["case_id"] for x in lignes]
    if len(ids) != len(set(ids)):
        raise ErreurExecutionVAL("Identifiant dupliqué dans les prédictions.")
    if set(ids) != ids_attendus:
        raise ErreurExecutionVAL("Prédictions manquantes ou identifiants inconnus.")
    return lignes


def executer_systeme(package: str | Path, frozen_commit: str,
                     system_id: str, commande: Sequence[str],
                     output_path: str | Path, timeout_seconds: int = 120) -> dict[str, Any]:
    """Transmet cases.jsonl sur stdin et conserve stdout seulement s'il est valide."""
    if not isinstance(system_id, str) or not system_id.strip():
        raise ErreurExecutionVAL("system_id doit être un texte non vide.")
    if (
        not isinstance(commande, (list, tuple)) or not commande
        or any(not isinstance(x, str) or not x for x in commande)
    ):
        raise ErreurExecutionVAL("La commande doit être une liste non vide de chaînes.")
    if type(timeout_seconds) is not int or timeout_seconds <= 0:
        raise ErreurExecutionVAL("timeout_seconds doit être un entier positif.")

    racine = Path(package)
    integrite = verifier_paquet(racine, frozen_commit, strict=True)
    manifeste = json.loads((racine / "manifest.json").read_text(encoding="utf-8"))
    chemin_cases = racine / manifeste["files"]["cases"]["path"]
    contenu_cases = chemin_cases.read_bytes()
    cases = _lire_jsonl(chemin_cases, "case_id")
    ids_attendus = {x["case_id"] for x in cases}

    destination = Path(output_path)
    try:
        destination.resolve(strict=False).relative_to(racine.resolve(strict=True))
    except ValueError:
        pass
    else:
        raise ErreurExecutionVAL("Les prédictions doivent être conservées hors du paquet VAL.")
    if destination.exists() or destination.is_symlink():
        raise ErreurExecutionVAL("Le fichier de sortie existe déjà ou est un lien.")
    destination.parent.mkdir(parents=True, exist_ok=True)

    environnement = {
        "PATH": os.environ.get("PATH", ""),
        "LANG": "C.UTF-8",
        "LC_ALL": "C.UTF-8",
        "PYTHONIOENCODING": "utf-8",
    }
    debut = time.monotonic()
    try:
        with tempfile.TemporaryDirectory(prefix="mec_d5p56_") as travail:
            resultat = subprocess.run(
                list(commande),
                input=contenu_cases,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=travail,
                env=environnement,
                timeout=timeout_seconds,
                check=False,
                shell=False,
            )
    except subprocess.TimeoutExpired as exc:
        raise ErreurExecutionVAL("Délai d'exécution dépassé.") from exc
    except OSError as exc:
        raise ErreurExecutionVAL(f"Impossible de lancer l'adaptateur : {exc}") from exc
    duree_ms = round((time.monotonic() - debut) * 1000)

    if resultat.returncode != 0:
        raise ErreurExecutionVAL(
            f"L'adaptateur a échoué (code {resultat.returncode}); "
            f"stderr_sha256={_sha256_octets(resultat.stderr)}."
        )
    predictions = _valider_predictions(resultat.stdout, ids_attendus)
    contenu_sortie = b"".join(
        (
            json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
            + "\n"
        ).encode("utf-8")
        for x in predictions
    )
    temporaire = destination.with_name(destination.name + ".tmp")
    if temporaire.exists():
        raise ErreurExecutionVAL("Fichier temporaire de sortie déjà présent.")
    try:
        temporaire.write_bytes(contenu_sortie)
        temporaire.replace(destination)
    except OSError:
        temporaire.unlink(missing_ok=True)
        raise

    return {
        "status": "predictions_sealed",
        "study_id": integrite["study_id"],
        "system_id": system_id,
        "frozen_commit": frozen_commit,
        "case_count": len(cases),
        "duration_ms": duree_ms,
        "command_sha256": _sha256_octets(
            json.dumps(list(commande), ensure_ascii=False).encode("utf-8")
        ),
        "predictions_sha256": _sha256_octets(contenu_sortie),
        "stderr_sha256": _sha256_octets(resultat.stderr),
        "output_path": str(destination),
        "network_isolation": "NOT_ENFORCED_BY_THIS_LAUNCHER",
        "warning": "Exécuter dans un bac à sable OS/conteneur sans réseau pour une vraie VAL.",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Exécute un système gelé sur les seuls cas D5-P56."
    )
    parser.add_argument("--package", required=True)
    parser.add_argument("--frozen-commit", required=True)
    parser.add_argument("--system-id", required=True)
    parser.add_argument("--command-json", required=True,
                        help="Tableau JSON d'arguments, sans shell.")
    parser.add_argument("--output", required=True)
    parser.add_argument("--timeout", type=int, default=120)
    args = parser.parse_args(argv)
    try:
        commande = json.loads(args.command_json)
        resultat = executer_systeme(
            args.package, args.frozen_commit, args.system_id,
            commande, args.output, args.timeout
        )
    except (json.JSONDecodeError, ErreurPaquetVAL, ErreurExecutionVAL, OSError) as exc:
        print(f"ERREUR EXECUTION VAL : {exc}", file=sys.stderr)
        return 2
    print(json.dumps(resultat, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
