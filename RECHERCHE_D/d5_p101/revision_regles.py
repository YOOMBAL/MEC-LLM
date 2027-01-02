# -*- coding: utf-8 -*-
"""D5-P101 — révision traçable des règles candidates face aux contre-exemples.

Une observation est ajoutée au journal; la règle source n'est jamais réécrite.
Un contre-exemple déclenche une suspension de l'usage prédictif et une proposition
de révision. Toute décision de maintien, restriction ou retrait reste humaine.
"""
from __future__ import annotations

import hashlib
import json
from typing import Iterable

SCHEMA = "MEC-LLM-D5-P101-1"
TYPES = {"TEMOIN", "CONTRE_EXEMPLE"}
DECISIONS = {"MAINTENIR", "RESTREINDRE", "RETIRER"}


class ErreurP101(ValueError):
    pass


def _canonique(objet: dict) -> str:
    return json.dumps(objet, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _sha(objet: dict) -> str:
    return hashlib.sha256(_canonique(objet).encode("utf-8")).hexdigest()


def _valider_regle(regle: dict) -> None:
    if not isinstance(regle, dict) or not regle.get("antecedent") or not regle.get("consequent"):
        raise ErreurP101("regle_source_invalide")
    if not isinstance(regle.get("statut"), str):
        raise ErreurP101("statut_source_absent")


def creer_dossier(regle: dict) -> dict:
    """Fige la règle d'origine et ouvre un journal vide."""
    _valider_regle(regle)
    copie = json.loads(json.dumps(regle, ensure_ascii=False))
    return {
        "schema": SCHEMA,
        "empreinte_regle_origine": _sha(copie),
        "regle_origine": copie,
        "evenements": [],
        "decision_humaine": None,
        "empreinte_journal": _sha({"evenements": []}),
        "qualification": "DOSSIER_DE_REVISION_APPEND_ONLY_NON_VALIDE",
    }


def ajouter_observation(
    dossier: dict, *, identifiant: str, type_observation: str,
    reference_preuve: str, groupe_source: str,
) -> dict:
    """Retourne un nouveau dossier avec une observation ajoutée, sans mutation."""
    _valider_dossier(dossier)
    if type_observation not in TYPES:
        raise ErreurP101("type_observation_inconnu")
    for nom, valeur in (("identifiant", identifiant), ("reference_preuve", reference_preuve),
                        ("groupe_source", groupe_source)):
        if not isinstance(valeur, str) or not valeur.strip():
            raise ErreurP101(nom + "_requis")
    if any(e["identifiant"] == identifiant for e in dossier["evenements"]):
        raise ErreurP101("identifiant_evenement_deja_utilise")
    precedent = dossier["empreinte_journal"]
    evenement = {
        "numero": len(dossier["evenements"]) + 1,
        "identifiant": identifiant,
        "type": type_observation,
        "reference_preuve": reference_preuve,
        "groupe_source": groupe_source,
        "empreinte_precedente": precedent,
    }
    evenement["empreinte"] = _sha(evenement)
    nouveau = json.loads(json.dumps(dossier, ensure_ascii=False))
    nouveau["evenements"].append(evenement)
    nouveau["empreinte_journal"] = _sha({"evenements": nouveau["evenements"]})
    nouveau["decision_humaine"] = None
    return nouveau


def _valider_dossier(dossier: dict) -> None:
    if not isinstance(dossier, dict) or dossier.get("schema") != SCHEMA:
        raise ErreurP101("dossier_p101_invalide")
    _valider_regle(dossier.get("regle_origine"))
    if dossier.get("empreinte_regle_origine") != _sha(dossier["regle_origine"]):
        raise ErreurP101("regle_origine_alteree")
    evenements = dossier.get("evenements")
    if not isinstance(evenements, list):
        raise ErreurP101("journal_invalide")
    precedent = _sha({"evenements": []})
    ids = set()
    for index, evenement in enumerate(evenements, 1):
        if not isinstance(evenement, dict):
            raise ErreurP101("evenement_invalide")
        copie = dict(evenement)
        empreinte = copie.pop("empreinte", None)
        if (evenement.get("numero") != index or
            evenement.get("empreinte_precedente") != precedent or
            evenement.get("identifiant") in ids or
            evenement.get("type") not in TYPES or empreinte != _sha(copie)):
            raise ErreurP101("chaine_evenements_invalide")
        ids.add(evenement["identifiant"])
        # Le champ empreinte_precedente référence l'empreinte du journal
        # cumulatif précédent, pas l'empreinte isolée du dernier événement.
        precedent = _sha({"evenements": evenements[:index]})
    if dossier.get("empreinte_journal") != _sha({"evenements": evenements}):
        raise ErreurP101("empreinte_journal_invalide")


def analyser_revision(dossier: dict) -> dict:
    """Distingue corroborations et contradictions; ne décide pas du sort de la règle."""
    _valider_dossier(dossier)
    temoins = [e for e in dossier["evenements"] if e["type"] == "TEMOIN"]
    contre = [e for e in dossier["evenements"] if e["type"] == "CONTRE_EXEMPLE"]
    groupes_contre = sorted({e["groupe_source"] for e in contre})
    if contre:
        statut = "A_REEXAMINER_CONTRE_EXEMPLE_PRESENT"
        recommandation = "SUSPENDRE_USAGE_PREDICTIF_JUSQU_A_EXAMEN_HUMAIN"
    elif temoins:
        statut = "CORROBORATIONS_SANS_CONTRE_EXEMPLE_OBSERVE_NON_VALIDEE"
        recommandation = "POURSUIVRE_LES_TESTS_INDEPENDANTS"
    else:
        statut = "EN_ATTENTE_D_OBSERVATIONS"
        recommandation = "NE_PAS_UTILISER_COMME_REGLE_ACTIVE"
    return {
        "schema": SCHEMA,
        "empreinte_regle_origine": dossier["empreinte_regle_origine"],
        "empreinte_journal": dossier["empreinte_journal"],
        "nombre_temoins": len(temoins),
        "nombre_contre_exemples": len(contre),
        "groupes_sources_contre_exemples": groupes_contre,
        "statut_revision": statut,
        "recommandation": recommandation,
        "decision_humaine_requise": bool(contre),
        "regle_origine_preservee": True,
        "aucune_promotion_automatique": True,
    }


def enregistrer_decision_humaine(dossier: dict, *, decision: str, justification: str,
                                 reference_decideur: str) -> dict:
    """Enregistre une décision explicite sans altérer la règle ni son journal d'observations."""
    _valider_dossier(dossier)
    if decision not in DECISIONS:
        raise ErreurP101("decision_inconnue")
    if not isinstance(justification, str) or not justification.strip():
        raise ErreurP101("justification_requise")
    if not isinstance(reference_decideur, str) or not reference_decideur.strip():
        raise ErreurP101("reference_decideur_requise")
    nouveau = json.loads(json.dumps(dossier, ensure_ascii=False))
    nouveau["decision_humaine"] = {
        "decision": decision,
        "justification": justification,
        "reference_decideur": reference_decideur,
        "empreinte_journal_examine": dossier["empreinte_journal"],
    }
    return nouveau
