# -*- coding: utf-8 -*-
"""P104 — diagnostic conservateur des limites d'une connaissance.

Ce module ne certifie pas la vérité d'une proposition. Il décrit uniquement
l'état des éléments probants fournis et leurs limites de traçabilité.
"""
from __future__ import annotations

from collections.abc import Mapping
from copy import deepcopy

SCHEMA = "MEC-LLM-D5-P104-v1"
POSITIONS = {"POUR", "CONTRE"}
STATUTS = {"OBSERVATION", "HYPOTHESE", "DECISION_HUMAINE", "INCONNUE"}


class ErreurP104(ValueError):
    """Entrée P104 invalide."""


def _texte(valeur, champ):
    if not isinstance(valeur, str) or not valeur.strip():
        raise ErreurP104(f"{champ}_vide_ou_invalide")
    return valeur.strip()


def diagnostiquer(proposition: Mapping) -> dict:
    """Produit un diagnostic explicable sans promotion automatique.

    Chaque preuve doit porter id, reference, source_group et position.
    'independante' est une déclaration de métadonnée, jamais une preuve
    d'indépendance vérifiée par ce module.
    """
    if not isinstance(proposition, Mapping):
        raise ErreurP104("proposition_objet_requis")
    identifiant = _texte(proposition.get("id"), "id")
    enonce = _texte(proposition.get("proposition"), "proposition")
    statut = proposition.get("statut", "INCONNUE")
    if statut not in STATUTS:
        raise ErreurP104("statut_inconnu")
    preuves = proposition.get("preuves", [])
    if not isinstance(preuves, list):
        raise ErreurP104("preuves_liste_requise")

    ids = set()
    propres = []
    for index, preuve in enumerate(preuves):
        if not isinstance(preuve, Mapping):
            raise ErreurP104(f"preuve_{index}_objet_requis")
        pid = _texte(preuve.get("id"), "preuve_id")
        if pid in ids:
            raise ErreurP104("identifiant_preuve_duplique")
        ids.add(pid)
        reference = _texte(preuve.get("reference"), "reference")
        groupe = _texte(preuve.get("source_group"), "source_group")
        position = preuve.get("position")
        if position not in POSITIONS:
            raise ErreurP104("position_preuve_invalide")
        independante = preuve.get("independante", False)
        if not isinstance(independante, bool):
            raise ErreurP104("independante_booleen_requis")
        propres.append({
            "id": pid, "reference": reference, "source_group": groupe,
            "position": position, "independante_declaree": independante,
        })

    pour = [p for p in propres if p["position"] == "POUR"]
    contre = [p for p in propres if p["position"] == "CONTRE"]
    groupes_pour = sorted({p["source_group"] for p in pour})
    groupes_contre = sorted({p["source_group"] for p in contre})

    if statut == "DECISION_HUMAINE":
        diagnostic = "DECISION_HUMAINE_REQUISE"
        justification = "Le statut indique une décision humaine, mais sa validité et son autorité ne sont pas vérifiées ici."
    elif pour and contre:
        diagnostic = "CONTRADICTOIRE"
        justification = "Des éléments fournis soutiennent et contredisent la proposition."
    elif len(groupes_pour) >= 2:
        diagnostic = "ETAYEE_SANS_CONTRE_EXEMPLE_OBSERVE"
        justification = "Des éléments favorables proviennent d'au moins deux groupes déclarés distincts; aucune preuve contraire fournie."
    elif pour:
        diagnostic = "FAIBLEMENT_ETAYEE"
        justification = "Les éléments favorables ne proviennent que d'un seul groupe de source."
    elif contre:
        diagnostic = "CONTREDITE_PAR_LES_ELEMENTS_FOURNIS"
        justification = "Des éléments contraires sont fournis; leur portée externe n'est pas établie."
    else:
        diagnostic = "NON_ETABLIE"
        justification = "Aucun élément probant n'est fourni."

    actions = []
    if diagnostic in {"NON_ETABLIE", "FAIBLEMENT_ETAYEE"}:
        actions.append("collecter_des_sources_distinctes_et_tracables")
    if diagnostic in {"ETAYEE_SANS_CONTRE_EXEMPLE_OBSERVE", "FAIBLEMENT_ETAYEE"}:
        actions.append("chercher_activement_des_contre_exemples")
    if diagnostic == "CONTRADICTOIRE":
        actions.append("examiner_les_sources_et_resoudre_ou_conserver_le_desaccord")
    if statut == "HYPOTHESE":
        actions.append("conserver_comme_hypothese_sans_promotion_automatique")
    if statut == "DECISION_HUMAINE":
        actions.append("consulter_la_trace_de_decision_et_son_auteur")
    if not actions:
        actions.append("maintenir_le_diagnostic_et_reexaminer_si_nouvelle_preuve")

    return {
        "schema": SCHEMA,
        "id": identifiant,
        "proposition": enonce,
        "statut_epistemique_fourni": statut,
        "diagnostic": diagnostic,
        "justification": justification,
        "preuves": propres,
        "nombre_preuves_pour": len(pour),
        "nombre_preuves_contre": len(contre),
        "groupes_pour_declares": groupes_pour,
        "groupes_contre_declares": groupes_contre,
        "independance_verifiee": False,
        "verite_objective_etablie": False,
        "promotion_automatique": False,
        "actions_suivantes": actions,
    }


def diagnostiquer_lot(propositions) -> dict:
    """Diagnostique un lot sans modifier les objets d'entrée."""
    if not isinstance(propositions, list):
        raise ErreurP104("lot_liste_requis")
    ids = set()
    resultats = []
    for proposition in propositions:
        resultat = diagnostiquer(proposition)
        if resultat["id"] in ids:
            raise ErreurP104("identifiant_proposition_duplique")
        ids.add(resultat["id"])
        resultats.append(resultat)
    return {
        "schema": SCHEMA,
        "nombre_propositions": len(resultats),
        "resultats": resultats,
        "aucune_promotion_automatique": True,
    }
