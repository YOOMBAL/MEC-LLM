# -*- coding: utf-8 -*-
"""D5-P107 — intégrer les résultats d'expérience sans contaminer l'évaluation.

P107 ajoute des observations à un dossier, puis rediagnostique avec P105.
Une observation TEST produit un diagnostic d'évaluation isolé : elle ne modifie
jamais le dossier d'apprentissage/validation ni son historique de révision.
"""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path
import hashlib
import json
import sys

_P105 = Path(__file__).resolve().parent.parent / "d5_p105"
if str(_P105) not in sys.path:
    sys.path.insert(0, str(_P105))
from diagnostiquer_hypothese import diagnostiquer_hypothese, ErreurP105

SCHEMA = "MEC-LLM-D5-P107-v1"


class ErreurP107(ValueError):
    """Entrée, résultat ou transition P107 invalide."""


def _hash(obj):
    raw = json.dumps(obj, ensure_ascii=False, sort_keys=True,
                     separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _txt(obj, key):
    value = obj.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ErreurP107(key + "_requis")
    return value.strip()


def _verifier_plan(plan):
    if not isinstance(plan, dict):
        raise ErreurP107("plan_experience_objet_requis")
    pid = _txt(plan, "id")
    partition = plan.get("partition")
    if partition not in ("VALIDATION", "TEST"):
        raise ErreurP107("partition_plan_invalide")
    cibles = plan.get("hypotheses_cibles")
    if not isinstance(cibles, list) or not cibles or any(not isinstance(x, str) or not x.strip() for x in cibles):
        raise ErreurP107("hypotheses_cibles_invalides")
    if len(set(cibles)) != len(cibles):
        raise ErreurP107("hypothese_cible_dupliquee")
    return pid, partition, cibles


def _verifier_nouvelles_observations(plan_id, partition, hypothese_id, observations):
    if not isinstance(observations, list) or not observations:
        raise ErreurP107("resultats_experimentaux_requis")
    ids, refs = set(), set()
    for o in observations:
        if not isinstance(o, dict):
            raise ErreurP107("observation_resultat_invalide")
        oid = _txt(o, "id")
        ref = _txt(o, "reference_preuve")
        if oid in ids or ref in refs:
            raise ErreurP107("doublon_dans_les_nouveaux_resultats")
        ids.add(oid)
        refs.add(ref)
        if _txt(o, "candidat_id") != hypothese_id:
            raise ErreurP107("resultat_rattache_a_une_autre_hypothese")
        if o.get("partition") != partition:
            raise ErreurP107("partition_resultat_differente_du_plan")
        if o.get("experience_id") != plan_id:
            raise ErreurP107("resultat_non_rattache_au_plan")
    return ids, refs


def appliquer_resultats(plan_experience: dict, hypothese: dict,
                        observations_existantes: list[dict],
                        nouvelles_observations: list[dict],
                        historique: list[dict] | None = None) -> dict:
    """Intègre les résultats d'un plan et recalcule P105 sans effacer l'ancien état.

    Pour VALIDATION, les nouvelles observations rejoignent le dossier VALIDATION.
    Pour TEST, elles sont diagnostiquées dans une copie isolée et ne sont jamais
    ajoutées au dossier conservé ni à l'historique de révision.
    """
    plan_id, partition, cibles = _verifier_plan(plan_experience)
    if not isinstance(hypothese, dict):
        raise ErreurP107("hypothese_objet_requis")
    hid = _txt(hypothese, "id")
    if hid not in cibles:
        raise ErreurP107("hypothese_absente_des_cibles_du_plan")
    if not isinstance(observations_existantes, list):
        raise ErreurP107("observations_existantes_liste_requise")
    if historique is None:
        historique = []
    if not isinstance(historique, list):
        raise ErreurP107("historique_liste_requise")
    nouveaux = deepcopy(nouvelles_observations)
    new_ids, new_refs = _verifier_nouvelles_observations(plan_id, partition, hid, nouveaux)

    anciens_ids, anciennes_refs = set(), set()
    for o in observations_existantes:
        if not isinstance(o, dict):
            raise ErreurP107("observation_existante_invalide")
        anciens_ids.add(_txt(o, "id"))
        anciennes_refs.add(_txt(o, "reference_preuve"))
    if new_ids & anciens_ids or new_refs & anciennes_refs:
        raise ErreurP107("resultat_deja_present_dans_le_dossier")

    if partition == "TEST":
        dossier_test = deepcopy(observations_existantes) + nouveaux
        diag_test = diagnostiquer_hypothese(hypothese, dossier_test)
        return {
            "schema": SCHEMA,
            "mode": "EVALUATION_TEST_ISOLEE",
            "diagnostic_evaluation": diag_test["diagnostics_separes"]["TEST"],
            "empreinte_diagnostic_evaluation": diag_test["empreinte_diagnostic"],
            "observations_conservees": deepcopy(observations_existantes),
            "historique_conserve": deepcopy(historique),
            "resultats_test_integrables_au_dossier": False,
            "resultats_test_utilises_pour_induction": False,
            "decision_automatique": None,
            "verite_objective_etablie": False,
        }

    dossier = deepcopy(observations_existantes) + nouveaux
    diagnostic = diagnostiquer_hypothese(hypothese, dossier)
    nouvel_historique = deepcopy(historique)
    prefix = _hash(nouvel_historique)
    evenement = {
        "id": f"evidence_{len(nouvel_historique) + 1:06d}",
        "sequence": len(nouvel_historique) + 1,
        "type": "INTEGRATION_RESULTATS_VALIDATION",
        "plan_experience_id": plan_id,
        "hypothese_id": hid,
        "references_ajoutees": sorted(new_refs),
        "empreinte_diagnostic_avant": _hash(observations_existantes),
        "empreinte_diagnostic_apres": diagnostic["empreinte_diagnostic"],
        "empreinte_historique_precedent": prefix,
    }
    evenement["empreinte_evenement"] = _hash(evenement)
    nouvel_historique.append(evenement)
    return {
        "schema": SCHEMA,
        "mode": "MISE_A_JOUR_VALIDATION",
        "diagnostic": diagnostic,
        "observations_conservees": dossier,
        "historique": nouvel_historique,
        "nombre_observations_ajoutees": len(nouveaux),
        "references_ajoutees": sorted(new_refs),
        "promotion_automatique": False,
        "decision_automatique": None,
        "independance_des_sources_verifiee": False,
        "verite_objective_etablie": False,
    }


def verifier_historique_p107(historique: list[dict]) -> dict:
    """Vérifie l'intégrité de la chaîne append-only P107."""
    if not isinstance(historique, list):
        raise ErreurP107("historique_liste_requise")
    prefix = []
    for i, event in enumerate(historique, start=1):
        if not isinstance(event, dict):
            raise ErreurP107("evenement_invalide")
        if event.get("id") != f"evidence_{i:06d}" or event.get("sequence") != i:
            raise ErreurP107("ordre_historique_invalide")
        if event.get("empreinte_historique_precedent") != _hash(prefix):
            raise ErreurP107("chaine_historique_invalide")
        copie = dict(event)
        empreinte = copie.pop("empreinte_evenement", None)
        if empreinte != _hash(copie):
            raise ErreurP107("empreinte_evenement_invalide")
        prefix.append(dict(event))
    return {"schema": SCHEMA, "valide": True, "nombre_evenements": len(prefix),
            "verite_des_observations_non_verifiee": True}
