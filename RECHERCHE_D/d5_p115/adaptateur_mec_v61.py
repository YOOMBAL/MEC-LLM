# -*- coding: utf-8 -*-
"""D5-P115 — adaptateur du pipeline réel MEC-LLM V61 (M13 + M14).

Entrée JSONL : {"case_id": "...", "input": "phrase française", ...}
Sortie JSONL : contrat D5-P56, prediction = REP_SEMANTIQUE_V61 structurée.

L'adaptateur ne lit ni références, ni labels, ni partitions d'annotations.
M15 (coréférence inter-phrases) n'est pas inclus dans ce périmètre.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
from typing import Any, Iterable, TextIO

SCHEMA_ADAPTATEUR = "MEC-LLM-D5-P115-v1"
SCHEMA_REP = "REP_SEMANTIQUE_V61"
VERSION_REP = "1.0.0"

_REPO_ROOT = Path(__file__).resolve().parents[2]
_V61_ROOT = _REPO_ROOT / "V61_EXPERIMENTAL"
_MODULES = _V61_ROOT / "modules"
if not _MODULES.is_dir():
    raise RuntimeError("Modules V61 introuvables : " + str(_MODULES))
if str(_MODULES) not in sys.path:
    sys.path.insert(0, str(_MODULES))

from mec_m13_perception_v61 import PerceptionLinguistique  # noqa: E402
from mec_m14_semantique_v61 import ConstructeurSemantiqueM14  # noqa: E402
from mec_validateur_semantique_v61 import ValideurSemantique  # noqa: E402


class ErreurP115(ValueError):
    """Entrée ou structure incompatible avec l'adaptateur MEC V61."""


def _sha256_texte(texte: str) -> str:
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


def _valider_cas(cas: Any) -> tuple[str, str]:
    if not isinstance(cas, dict):
        raise ErreurP115("cas_objet_json_requis")
    autorises = {"case_id", "input", "partition"}
    interdits = {"expected", "reference", "references", "label", "labels"}
    if set(cas) & interdits:
        raise ErreurP115("donnees_de_reference_interdites_dans_entree")
    if set(cas) - autorises:
        raise ErreurP115("champs_entree_non_autorises")
    case_id = cas.get("case_id")
    surface = cas.get("input")
    if not isinstance(case_id, str) or not case_id.strip():
        raise ErreurP115("case_id_texte_non_vide_requis")
    if not isinstance(surface, str):
        raise ErreurP115("input_doit_etre_une_phrase_textuelle")
    if not surface.strip():
        raise ErreurP115("input_vide_refuse")
    partition = cas.get("partition")
    if partition is not None and (not isinstance(partition, str) or not partition.strip()):
        raise ErreurP115("partition_si_presente_doit_etre_un_texte_non_vide")
    return case_id.strip(), surface


def predire_cas(cas: dict[str, Any]) -> dict[str, Any]:
    """Exécute M13 puis M14 ; retourne une REP validée ou une abstention."""
    case_id, surface = _valider_cas(cas)
    empreinte_source = _sha256_texte(surface)
    preuve_source = "SURFACE_SHA256:" + empreinte_source

    # Instances isolées par cas : aucun état de contexte n'est partagé entre cas.
    m13 = PerceptionLinguistique()
    resultat_m13 = m13.analyser(surface, identifiant="P115-" + case_id)
    constructeur = ConstructeurSemantiqueM14("P115-" + case_id)
    representation = constructeur.construire(
        resultat_m13, identifiant="P115-" + case_id
    )

    reps = representation if isinstance(representation, list) else (
        [representation] if isinstance(representation, dict) else []
    )
    validations = [constructeur.valideur.valider(rep) for rep in reps]
    structure_valide = bool(reps) and all(v.get("ok") is True for v in validations)
    diagnostics = {
        "adapter_schema": SCHEMA_ADAPTATEUR,
        "moteur": "V61_M13_PERCEPTION_PLUS_M14_SEMANTIQUE",
        "rep_schema": SCHEMA_REP,
        "rep_version": VERSION_REP,
        "m13_phrase_count": len(resultat_m13.get("phrases", [])),
        "m13_token_count": sum(
            len(ph.get("tokens", [])) for ph in resultat_m13.get("phrases", [])
        ),
        "m13_unknown_forms": list(resultat_m13.get("elements_inconnus", [])),
        "rep_validation": [
            {"ok": bool(v.get("ok")), "errors": v.get("erreurs", [])}
            for v in validations
        ],
        "semantic_statuses": [rep.get("statut_global") for rep in reps],
        "source_traceability": "SHA256_SURFACE_COMPLETE",
        "rule_traceability": "NON_DISPONIBLE_AU_NIVEAU_REGLE_PAR_ASSERTION",
        "scope": "M13_M14_MONO_PHRASE; M15_NON_INTEGRE",
    }

    if not structure_valide:
        return {
            "case_id": case_id,
            "prediction": None,
            "abstain": True,
            "rule_ids": [],
            "evidence_ids": [preuve_source],
            "diagnostics": diagnostics,
        }

    # Une phrase produit un objet REP ; plusieurs phrases restent une liste de
    # REPs distinctes. Aucun état de coréférence inter-phrases n'est simulé.
    prediction = reps[0] if len(reps) == 1 else reps
    return {
        "case_id": case_id,
        "prediction": prediction,
        "abstain": False,
        # M13/M14 ne publient pas encore de trace de règles déclenchées par élément.
        # Ne pas inventer de R-D-* prétendument activées.
        "rule_ids": [],
        "evidence_ids": [preuve_source],
        "diagnostics": diagnostics,
    }


def predire_lot(cas: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    sorties = []
    ids = set()
    for item in cas:
        case_id, _ = _valider_cas(item)
        if case_id in ids:
            raise ErreurP115("case_id_duplique")
        ids.add(case_id)
        sorties.append(predire_cas(item))
    return sorties


def traiter_flux(flux_entree: TextIO | None = None,
                 flux_sortie: TextIO | None = None) -> int:
    entree = flux_entree or sys.stdin
    sortie = flux_sortie or sys.stdout
    predictions = []
    ids = set()
    for numero, ligne in enumerate(entree, 1):
        if not ligne.strip():
            raise ErreurP115(f"ligne_vide:{numero}")
        try:
            cas = json.loads(ligne)
        except json.JSONDecodeError as exc:
            raise ErreurP115(f"jsonl_invalide:{numero}") from exc
        case_id, _ = _valider_cas(cas)
        if case_id in ids:
            raise ErreurP115("case_id_duplique")
        ids.add(case_id)
        predictions.append(predire_cas(cas))
    for prediction in predictions:
        sortie.write(json.dumps(
            prediction, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ) + "\n")
    return len(predictions)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Adaptateur MEC-LLM V61 M13/M14 vers le contrat JSONL D5-P56."
    )
    parser.add_argument(
        "--self-check", action="store_true",
        help="analyse une phrase de contrôle locale sans lire de référence."
    )
    args = parser.parse_args(argv)
    try:
        if args.self_check:
            resultat = predire_cas({
                "case_id": "P115-SELF-CHECK",
                "input": "Fatou a lavé les habits.",
            })
            print(json.dumps(resultat, ensure_ascii=False, indent=2, sort_keys=True))
            return 0 if not resultat["abstain"] else 1
        traiter_flux()
    except (OSError, UnicodeError, json.JSONDecodeError, ErreurP115,
            TypeError, ValueError) as exc:
        print("ERREUR P115 : " + str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
