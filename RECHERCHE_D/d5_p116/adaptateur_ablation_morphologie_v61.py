# -*- coding: utf-8 -*-
"""D5-P116 — système A : ablation ciblée des annotations morphologiques M13.

Mêmes M13/M14 V61 et même entrée que M. Avant M14, les annotations de formes
verbales produites par M13 sont retirées des tokens. Les formes textuelles
restent visibles ; les heuristiques indépendantes de M14 ne sont pas supprimées.
"""
from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path
from typing import Any, TextIO

# Résoudre explicitement le module partagé P115 : le script A doit fonctionner
# même lorsqu'il est lancé depuis un répertoire de travail temporaire externe.
_REPO_ROOT = Path(__file__).resolve().parents[2]
_P115_DIR = _REPO_ROOT / "RECHERCHE_D" / "d5_p115"
if str(_P115_DIR) not in sys.path:
    sys.path.insert(0, str(_P115_DIR))

from adaptateur_mec_v61 import (
    _sha256_texte,
    _valider_cas,
    SCHEMA_ADAPTATEUR,
    SCHEMA_REP,
    VERSION_REP,
)
from mec_m13_perception_v61 import PerceptionLinguistique
from mec_m14_semantique_v61 import ConstructeurSemantiqueM14

SCHEMA_ABLATION = "MEC-LLM-D5-P116-ABLATION-MORPHOLOGIE-v1"


class ErreurP116(ValueError):
    """Entrée ou flux invalide pour le système d'ablation A."""


def retirer_annotations_morphologiques(resultat_m13: dict) -> tuple[dict, dict]:
    """Copie le résultat M13 puis retire les annotations morphologiques verbales."""
    if not isinstance(resultat_m13, dict) or not isinstance(resultat_m13.get("phrases"), list):
        raise ErreurP116("resultat_m13_invalide")
    ablate = copy.deepcopy(resultat_m13)
    formes_retirees = []
    jetons_modifies = 0
    for phrase in ablate["phrases"]:
        if not isinstance(phrase, dict) or not isinstance(phrase.get("tokens"), list):
            raise ErreurP116("phrase_m13_sans_liste_tokens")
        for token in phrase["tokens"]:
            if not isinstance(token, dict):
                raise ErreurP116("token_m13_invalide")
            categorie = token.get("categorie_probable")
            a_morphologie = (
                bool(token.get("forme_verbale"))
                or bool(token.get("forme_verbale_ambigue"))
                or categorie in {"forme_verbale", "forme_verbale_ambigue"}
            )
            if not a_morphologie:
                continue
            formes_retirees.append(token.get("forme", ""))
            for cle in (
                "forme_verbale", "forme_verbale_ambigue", "lemme_probable",
                "temps_probable", "personne_nombre_probable", "resolution",
            ):
                token.pop(cle, None)
            if categorie in {"forme_verbale", "forme_verbale_ambigue"}:
                token["categorie_probable"] = "inconnu"
            jetons_modifies += 1
        # Cette liste est une synthèse directe des annotations verbales M13 :
        # elle est également neutralisée pour éviter de les réinjecter à M14.
        phrase["formes_verbales_conjuguees"] = []
    return ablate, {
        "schema": SCHEMA_ABLATION,
        "removed_token_count": jetons_modifies,
        "removed_surface_forms": formes_retirees,
        "remaining_surface_text": True,
        "m14_heuristics_preserved": True,
    }


def predire_cas_ablation(cas: dict[str, Any]) -> dict[str, Any]:
    case_id, surface = _valider_cas(cas)
    source_id = "SURFACE_SHA256:" + _sha256_texte(surface)

    m13 = PerceptionLinguistique()
    resultat_m13 = m13.analyser(surface, identifiant="P116-" + case_id)
    m13_ablate, detail_ablation = retirer_annotations_morphologiques(resultat_m13)

    m14 = ConstructeurSemantiqueM14("P116-" + case_id)
    representation = m14.construire(m13_ablate, identifiant="P116-" + case_id)
    reps = representation if isinstance(representation, list) else (
        [representation] if isinstance(representation, dict) else []
    )
    validations = [m14.valideur.valider(rep) for rep in reps]
    valide = bool(reps) and all(v.get("ok") is True for v in validations)
    diagnostics = {
        "adapter_schema": SCHEMA_ADAPTATEUR,
        "ablation_schema": SCHEMA_ABLATION,
        "system_id": "A",
        "engine": "V61_M13_MORPHOLOGY_ABLATED_PLUS_M14",
        "rep_schema": SCHEMA_REP,
        "rep_version": VERSION_REP,
        "ablation": detail_ablation,
        "m13_unknown_forms_before_ablation": list(
            resultat_m13.get("elements_inconnus", [])
        ),
        "rep_validation": [
            {"ok": bool(v.get("ok")), "errors": v.get("erreurs", [])}
            for v in validations
        ],
        "semantic_statuses": [rep.get("statut_global") for rep in reps],
        "source_traceability": "SHA256_SURFACE_COMPLETE",
        "rule_traceability": "NON_DISPONIBLE_AU_NIVEAU_REGLE_PAR_ASSERTION",
        "ablation_boundary": (
            "Les heuristiques internes M14 et ses listes restent actives ; "
            "seules les annotations morphologiques verbales M13 sont retirées."
        ),
    }
    return {
        "case_id": case_id,
        "prediction": (reps[0] if len(reps) == 1 else reps) if valide else None,
        "abstain": not valide,
        "rule_ids": [],
        "evidence_ids": [source_id],
        "diagnostics": diagnostics,
    }


def traiter_flux(flux_entree: TextIO | None = None,
                 flux_sortie: TextIO | None = None) -> int:
    entree, sortie = flux_entree or sys.stdin, flux_sortie or sys.stdout
    lignes, ids = [], set()
    for numero, ligne in enumerate(entree, 1):
        if not ligne.strip():
            raise ErreurP116(f"ligne_vide:{numero}")
        try:
            cas = json.loads(ligne)
        except json.JSONDecodeError as exc:
            raise ErreurP116(f"jsonl_invalide:{numero}") from exc
        case_id, _ = _valider_cas(cas)
        if case_id in ids:
            raise ErreurP116("case_id_duplique")
        ids.add(case_id)
        lignes.append(predire_cas_ablation(cas))
    for prediction in lignes:
        sortie.write(json.dumps(
            prediction, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ) + "\n")
    return len(lignes)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Système A : ablation de la morphologie M13 dans le pipeline V61."
    )
    parser.add_argument("--self-check", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.self_check:
            resultat = predire_cas_ablation({
                "case_id": "P116-SELF-CHECK", "input": "Mamadou dort."
            })
            print(json.dumps(resultat, ensure_ascii=False, indent=2, sort_keys=True))
            return 0 if not resultat["abstain"] else 1
        traiter_flux()
    except (OSError, UnicodeError, json.JSONDecodeError, ErreurP116,
            TypeError, ValueError) as exc:
        print("ERREUR P116 : " + str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
