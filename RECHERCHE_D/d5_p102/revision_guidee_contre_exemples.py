# -*- coding: utf-8 -*-
"""D5-P102 — affinements candidats guidés par contre-exemples.

Les caractéristiques sont purement orthographiques. Elles servent à formuler
des hypothèses plus étroites, jamais à leur attribuer une valeur grammaticale.
"""
from __future__ import annotations

import json
import os
import sys
from typing import Any

_P101 = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "d5_p101"))
if _P101 not in sys.path:
    sys.path.insert(0, _P101)
from revision_regles import analyser_revision, ErreurP101  # type: ignore

SCHEMA = "MEC-LLM-D5-P102-1"


class ErreurP102(ValueError):
    pass


def _features(forme: str) -> dict[str, Any]:
    if not isinstance(forme, str) or not forme.strip():
        raise ErreurP102("forme_requise")
    s = forme.strip().casefold()
    n = len(s)
    return {
        "initiale": s[0],
        "finale": s[-1],
        "longueur_classe": "1-3" if n <= 3 else "4-6" if n <= 6 else "7+",
        "contient_apostrophe": "'" in s or "’" in s,
        "contient_tiret": "-" in s,
    }


def _valider_observation(o: dict, *, avec_evenement: bool) -> None:
    if not isinstance(o, dict):
        raise ErreurP102("observation_invalide")
    requis = ["forme", "antecedent_present", "consequent_present", "groupe_source", "reference_preuve"]
    if avec_evenement:
        requis.append("evenement_id")
    if any(k not in o for k in requis):
        raise ErreurP102("champ_observation_manquant")
    if not isinstance(o["antecedent_present"], bool) or not isinstance(o["consequent_present"], bool):
        raise ErreurP102("presence_doivent_etre_booleennes")
    if not o["antecedent_present"]:
        raise ErreurP102("observation_hors_antecedent")
    for k in ("groupe_source", "reference_preuve"):
        if not isinstance(o[k], str) or not o[k].strip():
            raise ErreurP102(k + "_requis")
    _features(o["forme"])


def proposer_affinements(dossier_p101: dict, observations: list[dict], *,
                         min_temoins: int = 2, min_groupes: int = 2) -> dict:
    """Induit des conditions orthographiques discriminantes sur TRAIN seulement."""
    try:
        analyse = analyser_revision(dossier_p101)
    except (ErreurP101, TypeError, KeyError) as exc:
        raise ErreurP102("dossier_p101_invalide") from exc
    if analyse["nombre_contre_exemples"] < 1:
        raise ErreurP102("contre_exemple_p101_obligatoire")
    if min_temoins < 2 or min_groupes < 2:
        raise ErreurP102("seuils_minimaux_inferieurs_a_deux")
    if not isinstance(observations, list):
        raise ErreurP102("observations_doivent_etre_une_liste")
    evenements = {e["identifiant"]: e for e in dossier_p101["evenements"]}
    ids = set()
    train = []
    for o in observations:
        _valider_observation(o, avec_evenement=True)
        eid = o["evenement_id"]
        if eid in ids or eid not in evenements:
            raise ErreurP102("evenement_absent_ou_duplique")
        ids.add(eid)
        ev = evenements[eid]
        attendu = "TEMOIN" if o["consequent_present"] else "CONTRE_EXEMPLE"
        if ev["type"] != attendu or ev["groupe_source"] != o["groupe_source"] or ev["reference_preuve"] != o["reference_preuve"]:
            raise ErreurP102("observation_incoherente_avec_journal_p101")
        train.append((o, _features(o["forme"])))
    if ids != set(evenements):
        raise ErreurP102("chaque_evenement_p101_doit_etre_documente")
    positifs = [(o, f) for o, f in train if o["consequent_present"]]
    negatifs = [(o, f) for o, f in train if not o["consequent_present"]]
    formes = {o["forme"].strip().casefold() for o, _ in positifs}
    groupes = {o["groupe_source"] for o, _ in positifs}
    if len(positifs) < min_temoins or len(formes) < min_temoins or len(groupes) < min_groupes:
        return {"schema": SCHEMA, "candidats": [], "statut": "TEMOINS_INDEPENDANTS_INSUFFISANTS",
                "aucune_promotion_automatique": True}
    noms = sorted(positifs[0][1])
    candidats = []
    for nom in noms:
        valeur = positifs[0][1][nom]
        if all(f[nom] == valeur for _, f in positifs) and all(f[nom] != valeur for _, f in negatifs):
            candidats.append({
                "id": f"affinement_{nom}_{str(valeur).replace(' ', '_')}",
                "condition": {"caracteristique": nom, "valeur": valeur},
                "expression_candidate": f"antecedent ET {nom}={valeur} => consequent",
                "temoins_train": len(positifs),
                "formes_temoin_distinctes": len(formes),
                "groupes_sources_temoin": sorted(groupes),
                "contre_exemples_train_ecartes": len(negatifs),
                "statut": "HYPOTHESE_CANDIDATE_NON_VALIDEE",
            })
    return {
        "schema": SCHEMA,
        "empreinte_journal_p101": dossier_p101["empreinte_journal"],
        "regle_origine_preservee": True,
        "candidats": candidats,
        "statut": "CANDIDATS_PROPOSES" if candidats else "AUCUN_AFFINEMENT_DISCRIMINANT",
        "aucune_promotion_automatique": True,
        "note": "La discrimination sur TRAIN peut être un surajustement orthographique.",
    }


def evaluer_affinements(proposition: dict, observations_validation: list[dict]) -> dict:
    """Évalue sans modifier les candidats; validation ne participe jamais à l'induction."""
    if not isinstance(proposition, dict) or proposition.get("schema") != SCHEMA:
        raise ErreurP102("proposition_p102_invalide")
    if not isinstance(observations_validation, list):
        raise ErreurP102("validation_do_it_etre_liste")
    val = []
    for o in observations_validation:
        _valider_observation(o, avec_evenement=False)
        val.append((o, _features(o["forme"])))
    resultats = []
    for c in proposition.get("candidats", []):
        cond = c["condition"]
        couverts = [(o, f) for o, f in val if f.get(cond["caracteristique"]) == cond["valeur"]]
        hits = sum(1 for o, _ in couverts if o["consequent_present"])
        contre = len(couverts) - hits
        resultats.append({
            "candidat_id": c["id"], "nombre_couverts": len(couverts),
            "temoins_validation": hits, "contre_exemples_validation": contre,
            "precision_observee": (hits / len(couverts)) if couverts else None,
            "statut": "NON_EVALUABLE_AUCUN_CAS" if not couverts else
                      "CONTREDIT_SUR_VALIDATION" if contre else "AUCUN_CONTRE_EXEMPLE_OBSERVE_NON_VALIDE",
        })
    return {"schema": SCHEMA, "resultats": resultats,
            "validation_utilisee_pour_induction": False,
            "aucune_promotion_automatique": True}
