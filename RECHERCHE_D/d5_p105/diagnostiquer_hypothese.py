# -*- coding: utf-8 -*-
"""D5-P105 — relier les observations de validation aux limites d'une hypothèse.

P105 ne réinduit aucune règle. Il sépare TRAIN des partitions d'évaluation,
diagnostique VALIDATION et TEST séparément via P104, et conserve l'historique
des révisions sans effacer les diagnostics antérieurs.
"""
from __future__ import annotations

from collections.abc import Mapping
from copy import deepcopy
from pathlib import Path
import hashlib
import json
import sys

_P104 = Path(__file__).resolve().parent.parent / "d5_p104"
if str(_P104) not in sys.path:
    sys.path.insert(0, str(_P104))
from diagnostic_limites_connaissance import diagnostiquer, ErreurP104

SCHEMA = "MEC-LLM-D5-P105-v1"
PARTITIONS = {"TRAIN", "VALIDATION", "TEST"}


class ErreurP105(ValueError):
    """Entrée ou transition d'état P105 invalide."""


def _texte(obj, cle):
    v = obj.get(cle)
    if not isinstance(v, str) or not v.strip():
        raise ErreurP105(cle + "_requis")
    return v.strip()


def _empreinte(obj):
    brut = json.dumps(obj, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(brut).hexdigest()


def diagnostiquer_hypothese(hypothese: Mapping, observations: list[dict]) -> dict:
    """Diagnostique séparément VALIDATION et TEST; TRAIN n'est jamais preuve externe.

    Chaque observation doit contenir id, candidat_id, partition, forme,
    antecedent_present, consequent_present, groupe_source et reference_preuve.
    Une observation ne peut être affectée qu'à une partition.
    """
    if not isinstance(hypothese, Mapping):
        raise ErreurP105("hypothese_objet_requis")
    hid = _texte(hypothese, "id")
    enonce = _texte(hypothese, "proposition")
    if not isinstance(observations, list):
        raise ErreurP105("observations_liste_requise")

    ids = set()
    references_partition = {}\n    references_vues = set()
    retenues = {"VALIDATION": [], "TEST": []}
    exclues_train = []
    hors_antecedent = []
    for index, o in enumerate(observations):
        if not isinstance(o, Mapping):
            raise ErreurP105(f"observation_{index}_objet_requis")
        oid = _texte(o, "id")
        if oid in ids:
            raise ErreurP105("identifiant_observation_duplique")
        ids.add(oid)
        if _texte(o, "candidat_id") != hid:
            raise ErreurP105("observation_rattachee_au_mauvais_candidat")
        partition = o.get("partition")
        if partition not in PARTITIONS:
            raise ErreurP105("partition_inconnue")
        ref = _texte(o, "reference_preuve")
        if ref in references_vues:
            raise ErreurP105("reference_preuve_dupliquee")
        references_vues.add(ref)
        if ref in references_partition and references_partition[ref] != partition:
            raise ErreurP105("reference_partagee_entre_partitions")
        references_partition[ref] = partition
        _texte(o, "groupe_source")
        independance = o.get("independance_declaree", False)
        if not isinstance(independance, bool):
            raise ErreurP105("independance_declaree_booleen_requis")
        if not isinstance(o.get("antecedent_present"), bool) or not isinstance(o.get("consequent_present"), bool):
            raise ErreurP105("indicateurs_presence_booleens_requis")
        _texte(o, "forme")
        if partition == "TRAIN":
            exclues_train.append(oid)
            continue
        if not o["antecedent_present"]:
            hors_antecedent.append(oid)
            continue
        retenues[partition].append({
            "id": oid,
            "reference": ref,
            "source_group": o["groupe_source"].strip(),
            "position": "POUR" if o["consequent_present"] else "CONTRE",
            "independante": independance,
        })

    diagnostics = {}
    for partition in ("VALIDATION", "TEST"):
        proposition = {
            "id": hid + "::" + partition,
            "proposition": enonce,
            "statut": "HYPOTHESE",
            "preuves": retenues[partition],
        }
        try:
            diagnostics[partition] = diagnostiquer(proposition)
        except ErreurP104 as exc:
            raise ErreurP105("diagnostic_p104_refuse") from exc

    return {
        "schema": SCHEMA,
        "hypothese_id": hid,
        "proposition": enonce,
        "diagnostics_separes": diagnostics,
        "observations_train_exclues": sorted(exclues_train),
        "observations_hors_antecedent_exclues": sorted(hors_antecedent),
        "aucun_melange_validation_test": True,
        "train_utilise_comme_preuve_externe": False,
        "hypothese_modifiee": False,
        "promotion_automatique": False,
        "empreinte_diagnostic": _empreinte({
            "hypothese": {"id": hid, "proposition": enonce},
            "diagnostics": diagnostics,
            "train_exclues": sorted(exclues_train),
            "hors_antecedent": sorted(hors_antecedent),
        }),
    }


def enregistrer_revision(historique: list[dict], diagnostic: dict,
                         decision_humaine: str, auteur: str) -> dict:
    """Ajoute un événement de révision sans réécrire les événements précédents.

    La décision est une annotation humaine déclarée, non une preuve de vérité.
    """
    if not isinstance(historique, list):
        raise ErreurP105("historique_liste_requis")
    if not isinstance(diagnostic, Mapping) or diagnostic.get("schema") != SCHEMA:
        raise ErreurP105("diagnostic_p105_requis")
    decision = _texte({"v": decision_humaine}, "v")
    auteur = _texte({"v": auteur}, "v")
    anciens = deepcopy(historique)
    ids = set()
    for event in anciens:
        if not isinstance(event, Mapping) or not isinstance(event.get("id"), str):
            raise ErreurP105("evenement_historique_invalide")
        if event["id"] in ids:
            raise ErreurP105("evenement_historique_duplique")
        ids.add(event["id"])
    sequence = len(anciens) + 1
    precedent = _empreinte(anciens)
    evenement = {
        "id": f"revision_{sequence:06d}",
        "sequence": sequence,
        "hypothese_id": diagnostic["hypothese_id"],
        "empreinte_diagnostic": diagnostic["empreinte_diagnostic"],
        "diagnostics_conserves": deepcopy(diagnostic["diagnostics_separes"]),
        "decision_humaine_declaree": decision,
        "auteur_declare": auteur,
        "empreinte_precedente": precedent,
    }
    evenement["empreinte_evenement"] = _empreinte(evenement)
    return {
        "schema": SCHEMA,
        "historique": anciens + [evenement],
        "nombre_evenements": sequence,
        "historique_entree_non_modifie": True,
        "decision_humaine_verifiee": False,
        "verite_objective_etablie": False,
    }


def verifier_historique(historique: list[dict]) -> dict:
    """Vérifie les empreintes cumulatives de la chaîne d'événements."""
    if not isinstance(historique, list):
        raise ErreurP105("historique_liste_requis")
    prefixe = []
    for index, event in enumerate(historique, start=1):
        if not isinstance(event, Mapping):
            raise ErreurP105("evenement_historique_invalide")
        attendu_id = f"revision_{index:06d}"
        if event.get("id") != attendu_id or event.get("sequence") != index:
            raise ErreurP105("ordre_historique_invalide")
        if event.get("empreinte_precedente") != _empreinte(prefixe):
            raise ErreurP105("chaine_historique_invalide")
        copie = dict(event)
        empreinte = copie.pop("empreinte_evenement", None)
        if empreinte != _empreinte(copie):
            raise ErreurP105("empreinte_evenement_invalide")
        prefixe.append(dict(event))
    return {"schema": SCHEMA, "valide": True,
            "nombre_evenements": len(prefixe),
            "verite_des_decisions_non_verifiee": True}
