# -*- coding: utf-8 -*-
"""D5-P56 — vérification d'intégrité d'un paquet VAL externe.

Ce module ne lance aucun moteur et ne calcule aucun score. Il vérifie le
paquet avant l'évaluation. Le jeu VAL doit rester hors du dépôt Git.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "d5-p56-val-1"
PARTITIONS = {
    "transfert_lexical",
    "transfert_structurel",
    "contre_exemples",
    "ambigu_hors_domaine",
}
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
COMMIT_RE = re.compile(r"^[0-9a-f]{40}$")


class ErreurPaquetVAL(ValueError):
    """Paquet VAL invalide ou non conforme."""


def _json_objet(chemin: Path) -> dict[str, Any]:
    try:
        valeur = json.loads(chemin.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ErreurPaquetVAL(f"JSON illisible : {chemin.name}: {exc}") from exc
    if not isinstance(valeur, dict):
        raise ErreurPaquetVAL(f"Un objet JSON est requis : {chemin.name}")
    return valeur


def _chemin_sûr(racine: Path, relatif: str) -> Path:
    if not isinstance(relatif, str) or not relatif or "\\" in relatif:
        raise ErreurPaquetVAL("Chemin de fichier invalide dans le manifeste.")
    p = Path(relatif)
    if p.is_absolute() or p.as_posix() != relatif or any(part in {"", ".", ".."} for part in p.parts):
        raise ErreurPaquetVAL(f"Chemin non relatif ou dangereux : {relatif!r}")
    courant = racine
    for partie in p.parts:
        courant = courant / partie
        if courant.is_symlink():
            raise ErreurPaquetVAL(f"Lien symbolique interdit : {relatif}")
    try:
        courant.resolve(strict=True).relative_to(racine.resolve(strict=True))
    except (OSError, ValueError) as exc:
        raise ErreurPaquetVAL(f"Fichier absent ou hors paquet : {relatif}") from exc
    if not courant.is_file():
        raise ErreurPaquetVAL(f"Fichier attendu : {relatif}")
    return courant


def _empreinte(chemin: Path) -> tuple[str, int]:
    h = hashlib.sha256()
    taille = 0
    with chemin.open("rb") as flux:
        for bloc in iter(lambda: flux.read(1024 * 1024), b""):
            h.update(bloc)
            taille += len(bloc)
    return h.hexdigest(), taille


def _lire_jsonl(chemin: Path, cle: str) -> list[dict[str, Any]]:
    lignes = []
    try:
        with chemin.open("r", encoding="utf-8", newline="") as flux:
            for numero, ligne in enumerate(flux, 1):
                if not ligne.strip():
                    raise ErreurPaquetVAL(
                        f"Ligne vide interdite : {chemin.name}:{numero}"
                    )
                try:
                    item = json.loads(ligne)
                except json.JSONDecodeError as exc:
                    raise ErreurPaquetVAL(
                        f"JSONL invalide : {chemin.name}:{numero}"
                    ) from exc
                if not isinstance(item, dict) or not isinstance(item.get(cle), str):
                    raise ErreurPaquetVAL(
                        f"Objet avec {cle!r} textuel requis : {chemin.name}:{numero}"
                    )
                if item[cle] != item[cle].strip() or not item[cle].strip():
                    raise ErreurPaquetVAL(
                        f"{cle} vide : {chemin.name}:{numero}"
                    )
                lignes.append(item)
    except (OSError, UnicodeError) as exc:
        raise ErreurPaquetVAL(f"JSONL illisible : {chemin.name}: {exc}") from exc
    return lignes


def verifier_paquet(racine_paquet: str | Path, commit_geLE: str,
                    strict: bool = True) -> dict[str, Any]:
    """Vérifie manifeste, chemins, SHA-256, schémas minimaux et cardinalités."""
    racine = Path(racine_paquet)
    if not racine.is_dir() or racine.is_symlink():
        raise ErreurPaquetVAL("Le paquet doit être un dossier réel, non un lien.")
    racine = racine.resolve(strict=True)
    if not COMMIT_RE.fullmatch(commit_geLE or ""):
        raise ErreurPaquetVAL("--frozen-commit doit être un SHA Git complet.")
    manifeste_path = _chemin_sûr(racine, "manifest.json")
    manifeste = _json_objet(manifeste_path)

    requis = {
        "schema_version", "study_id", "frozen_commit", "sealed_at_utc",
        "files", "case_count", "partition_counts",
    }
    manquants = sorted(requis - manifeste.keys())
    if manquants:
        raise ErreurPaquetVAL("Champs du manifeste absents : " + ", ".join(manquants))
    if manifeste["schema_version"] != SCHEMA_VERSION:
        raise ErreurPaquetVAL("Version de schéma VAL non prise en charge.")
    if manifeste["frozen_commit"] != commit_geLE:
        raise ErreurPaquetVAL("Le commit du manifeste ne correspond pas au commit gelé.")
    if not isinstance(manifeste["study_id"], str) or not manifeste["study_id"].strip():
        raise ErreurPaquetVAL("study_id doit être un texte non vide.")
    if not isinstance(manifeste["sealed_at_utc"], str) or not manifeste["sealed_at_utc"].strip():
        raise ErreurPaquetVAL("sealed_at_utc doit être un texte non vide.")

    fichiers = manifeste["files"]
    if not isinstance(fichiers, dict):
        raise ErreurPaquetVAL("files doit être un objet.")
    noms = {"cases", "references", "attestation"}
    if set(fichiers) != noms:
        raise ErreurPaquetVAL("files doit déclarer exactement cases, references et attestation.")

    chemins: dict[str, Path] = {}
    empreintes: dict[str, dict[str, Any]] = {}
    for nom in sorted(noms):
        declaration = fichiers[nom]
        if not isinstance(declaration, dict) or not {
            "path", "sha256", "byte_size"
        }.issubset(declaration):
            raise ErreurPaquetVAL(f"Déclaration incomplète : files.{nom}")
        if not isinstance(declaration["sha256"], str) or not SHA256_RE.fullmatch(declaration["sha256"]):
            raise ErreurPaquetVAL(f"SHA-256 invalide : files.{nom}")
        if type(declaration["byte_size"]) is not int or declaration["byte_size"] < 0:
            raise ErreurPaquetVAL(f"byte_size invalide : files.{nom}")
        chemin = _chemin_sûr(racine, declaration["path"])
        digest, taille = _empreinte(chemin)
        if digest != declaration["sha256"] or taille != declaration["byte_size"]:
            raise ErreurPaquetVAL(f"Intégrité incorrecte : files.{nom}")
        chemins[nom] = chemin
        empreintes[nom] = {"sha256": digest, "byte_size": taille}

    chemins_declares = {"manifest.json"} | {
        str(Path(fichiers[n]["path"]).as_posix()) for n in noms
    }
    if len(chemins_declares) != 4:
        raise ErreurPaquetVAL("Deux rôles de fichiers pointent vers le même chemin.")
    if strict:
        presents = {
            p.relative_to(racine).as_posix()
            for p in racine.rglob("*") if p.is_file() or p.is_symlink()
        }
        if presents != chemins_declares:
            raise ErreurPaquetVAL(
                "Le paquet strict contient des fichiers non déclarés ou des fichiers absents."
            )

    cases = _lire_jsonl(chemins["cases"], "case_id")
    references = _lire_jsonl(chemins["references"], "case_id")
    ids_cases = [x["case_id"] for x in cases]
    ids_refs = [x["case_id"] for x in references]
    if len(ids_cases) != len(set(ids_cases)):
        raise ErreurPaquetVAL("case_id dupliqué dans cases.jsonl.")
    if len(ids_refs) != len(set(ids_refs)):
        raise ErreurPaquetVAL("case_id dupliqué dans references.jsonl.")
    if any("expected" not in item for item in references):
        raise ErreurPaquetVAL("Champ expected absent dans references.jsonl.")
    if set(ids_cases) != set(ids_refs):
        raise ErreurPaquetVAL("Les identifiants des cas et références ne correspondent pas.")

    comptes: dict[str, int] = {p: 0 for p in PARTITIONS}
    for numero, item in enumerate(cases, 1):
        partition = item.get("partition")
        if not isinstance(partition, str) or partition not in PARTITIONS:
            raise ErreurPaquetVAL(f"Partition inconnue à la ligne {numero}.")
        if "input" not in item:
            raise ErreurPaquetVAL(f"Champ input absent à la ligne {numero}.")
        comptes[partition] += 1

    if type(manifeste["case_count"]) is not int or manifeste["case_count"] != len(cases):
        raise ErreurPaquetVAL("case_count ne correspond pas au nombre réel de cas.")
    declare = manifeste["partition_counts"]
    if not isinstance(declare, dict) or declare != comptes:
        raise ErreurPaquetVAL("partition_counts ne correspond pas aux cas réels.")

    return {
        "status": "integrity_ok",
        "study_id": manifeste["study_id"],
        "frozen_commit": commit_geLE,
        "case_count": len(cases),
        "partition_counts": comptes,
        "files": empreintes,
        "strict": strict,
        "note": "Aucune prédiction ni référence individuelle n'a été affichée.",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Vérifie l'intégrité d'un paquet VAL externe D5-P56."
    )
    parser.add_argument("--package", required=True, help="Dossier externe val_package.")
    parser.add_argument("--frozen-commit", required=True, help="SHA Git complet gelé.")
    parser.add_argument("--allow-extra-files", action="store_true",
                        help="Désactive le contrôle strict des fichiers supplémentaires.")
    args = parser.parse_args(argv)
    try:
        resultat = verifier_paquet(
            args.package, args.frozen_commit, strict=not args.allow_extra_files
        )
    except ErreurPaquetVAL as exc:
        print(f"ERREUR VAL : {exc}", file=sys.stderr)
        return 2
    print(json.dumps(resultat, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
