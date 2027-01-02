# -*- coding: utf-8 -*-
"""D5-P109 — contrat de caractéristiques et baselines communes D5-P56.

B0 : abstention systématique.
B1 : correspondance lexicale exacte apprise uniquement depuis TRAIN.
B2 : motifs symboliques explicitement fournis et gelés.
Ce module ne réalise pas l'extraction linguistique depuis le texte brut et
n'est pas l'adaptateur MEC-LLM complet.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

SCHEMA = "MEC-LLM-D5-P109-v1"
SYSTEMES = {"B0", "B1", "B2"}
CHAMPS_SORTIE = {"case_id", "prediction", "abstain", "rule_ids", "evidence_ids"}


class ErreurP109(ValueError):
    """Entrée, modèle ou prédiction non conforme au contrat P109."""


def _texte(v: Any, champ: str) -> str:
    if not isinstance(v, str) or not v.strip():
        raise ErreurP109(f"{champ}_texte_non_vide_requis")
    return v.strip()


def _scalaire(v: Any) -> bool:
    return v is None or type(v) in (str, int, float, bool)


def valider_features(features: Any) -> dict:
    if not isinstance(features, dict) or not features:
        raise ErreurP109("features_objet_non_vide_requis")
    resultat = {}
    for cle, valeur in features.items():
        nom = _texte(cle, "nom_feature")
        if not _scalaire(valeur):
            raise ErreurP109(f"feature_non_scalaire:{nom}")
        resultat[nom] = valeur
    return resultat


def valider_cas(cas: list[dict]) -> list[dict]:
    if not isinstance(cas, list):
        raise ErreurP109("cas_liste_requise")
    ids, sorties = set(), []
    for index, item in enumerate(cas):
        if not isinstance(item, dict):
            raise ErreurP109(f"cas_{index}_objet_requis")
        cid = _texte(item.get("case_id"), "case_id")
        if cid in ids:
            raise ErreurP109("case_id_duplique")
        ids.add(cid)
        entree = item.get("input")
        if not isinstance(entree, dict):
            raise ErreurP109("input_objet_requis")
        if set(entree) - {"surface", "features"}:
            raise ErreurP109("input_champs_non_autorises")
        surface = entree.get("surface", "")
        if not isinstance(surface, str):
            raise ErreurP109("surface_doit_etre_textuelle")
        sorties.append({
            "case_id": cid,
            "surface": surface,
            "features": valider_features(entree.get("features")),
        })
    return sorties


def construire_lexique_train(exemples_train: list[dict]) -> dict:
    """Construit une table de correspondance exacte ; les collisions restent ambiguës."""
    if not isinstance(exemples_train, list) or not exemples_train:
        raise ErreurP109("exemples_train_non_vides_requis")
    labels_par_cle = defaultdict(set)
    for item in exemples_train:
        if not isinstance(item, dict):
            raise ErreurP109("exemple_train_objet_requis")
        features = valider_features(item.get("features"))
        cle = _texte(features.get("lexical_key"), "lexical_key")
        label = _texte(item.get("label"), "label")
        labels_par_cle[cle].add(label)
    return {
        "schema": SCHEMA,
        "type": "LEXIQUE_EXACT",
        "entrees": {
            cle: {"labels": sorted(labels)}
            for cle, labels in sorted(labels_par_cle.items())
        },
        "source_de_donnees": "TRAIN_DECLARÉ_PAR_APPELANT",
        "utilise_validation": False,
        "utilise_test": False,
        "extraction_lexicale_effectuee": False,
    }


def valider_modele_lexical(modele: dict) -> dict:
    if not isinstance(modele, dict) or modele.get("schema") != SCHEMA or modele.get("type") != "LEXIQUE_EXACT":
        raise ErreurP109("modele_lexical_p109_requis")
    entrees = modele.get("entrees")
    if not isinstance(entrees, dict):
        raise ErreurP109("entrees_lexicales_objet_requis")
    propres = {}
    for cle, valeur in entrees.items():
        _texte(cle, "cle_lexicale")
        if not isinstance(valeur, dict) or not isinstance(valeur.get("labels"), list) or not valeur["labels"]:
            raise ErreurP109("labels_lexicaux_invalides")
        labels = sorted({_texte(x, "label_lexical") for x in valeur["labels"]})
        propres[cle] = labels
    return propres


def valider_modele_motifs(modele: dict) -> list[dict]:
    if not isinstance(modele, dict) or modele.get("schema") != SCHEMA or modele.get("type") != "MOTIFS_GELES":
        raise ErreurP109("modele_motifs_p109_requis")
    motifs = modele.get("patterns")
    if not isinstance(motifs, list):
        raise ErreurP109("patterns_liste_requise")
    ids, propres = set(), []
    for motif in motifs:
        if not isinstance(motif, dict):
            raise ErreurP109("motif_objet_requis")
        mid = _texte(motif.get("id"), "pattern_id")
        label = _texte(motif.get("label"), "pattern_label")
        conditions = valider_features(motif.get("conditions"))
        if mid in ids:
            raise ErreurP109("pattern_id_duplique")
        ids.add(mid)
        propres.append({"id": mid, "label": label, "conditions": conditions})
    return propres


def _sortie(case_id: str, prediction: Any = None, abstain: bool = True,
            rule_ids: list[str] | None = None,
            evidence_ids: list[str] | None = None) -> dict:
    return {
        "case_id": case_id,
        "prediction": prediction,
        "abstain": abstain,
        "rule_ids": list(rule_ids or []),
        "evidence_ids": list(evidence_ids or []),
    }


def predire(cas: list[dict], system_id: str, modele: dict | None = None) -> list[dict]:
    """Prédit avec B0/B1/B2 selon un même contrat JSONL, sans accès aux références."""
    if system_id not in SYSTEMES:
        raise ErreurP109("system_id_inconnu")
    valides = valider_cas(cas)
    if system_id == "B0":
        return [_sortie(x["case_id"]) for x in valides]

    if system_id == "B1":
        lexique = valider_modele_lexical(modele)
        sorties = []
        for item in valides:
            cle = item["features"].get("lexical_key")
            labels = lexique.get(cle, []) if isinstance(cle, str) else []
            if len(labels) == 1:
                sorties.append(_sortie(
                    item["case_id"], labels[0], False, ["LEX:" + cle],
                    ["FEATURE:lexical_key"]
                ))
            else:
                sorties.append(_sortie(item["case_id"]))
        return sorties

    motifs = valider_modele_motifs(modele)
    sorties = []
    for item in valides:
        applicables = [
            m for m in motifs
            if all(item["features"].get(k, object()) == v for k, v in m["conditions"].items())
        ]
        labels = sorted({m["label"] for m in applicables})
        if len(labels) == 1:
            sorties.append(_sortie(
                item["case_id"], labels[0], False,
                ["PATTERN:" + m["id"] for m in applicables],
                ["FEATURE:" + k for k in sorted({
                    k for m in applicables for k in m["conditions"]
                })]
            ))
        else:
            sorties.append(_sortie(item["case_id"]))
    return sorties


def traiter_flux(system_id: str, modele: dict | None = None,
                 flux_entree=None, flux_sortie=None) -> int:
    flux_entree = flux_entree or sys.stdin
    flux_sortie = flux_sortie or sys.stdout
    cas = []
    for numero, ligne in enumerate(flux_entree, 1):
        if not ligne.strip():
            raise ErreurP109(f"ligne_vide:{numero}")
        try:
            cas.append(json.loads(ligne))
        except json.JSONDecodeError as exc:
            raise ErreurP109(f"jsonl_invalide:{numero}") from exc
    predictions = predire(cas, system_id, modele)
    for item in predictions:
        flux_sortie.write(json.dumps(item, ensure_ascii=False, sort_keys=True) + "\n")
    return len(predictions)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Adaptateurs baselines D5-P56 au contrat JSONL.")
    parser.add_argument("--system-id", choices=sorted(SYSTEMES), required=True)
    parser.add_argument("--model-json")
    args = parser.parse_args(argv)
    try:
        modele = None
        if args.model_json:
            modele = json.loads(Path(args.model_json).read_text(encoding="utf-8"))
        elif args.system_id != "B0":
            raise ErreurP109("model_json_requis_pour_B1_B2")
        traiter_flux(args.system_id, modele)
    except (OSError, UnicodeError, json.JSONDecodeError, ErreurP109) as exc:
        print(f"ERREUR P109 : {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
