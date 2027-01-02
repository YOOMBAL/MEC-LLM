# -*- coding: utf-8 -*-
"""D5-P106 — priorisation transparente des prochaines expériences.

Le module ordonne des plans d'expérience selon les limites documentées par P104/P105.
Il ne calcule aucune probabilité, ne prédit pas la vérité et ne promeut aucune règle.
"""
from __future__ import annotations

from copy import deepcopy

SCHEMA = "MEC-LLM-D5-P106-1"

_PRIORITES = {
    "CONTRADICTOIRE": (1, "CRITIQUE", "RESOUDRE_DESACCORD"),
    "DECISION_HUMAINE_REQUISE": (1, "CRITIQUE", "OBTENIR_DECISION_HUMAINE_TRACEABLE"),
    "CONTREDITE_PAR_LES_ELEMENTS_FOURNIS": (2, "HAUTE", "REEXAMINER_CONTRE_EXEMPLES_ET_REPLIQUER"),
    "FAIBLEMENT_ETAYEE": (2, "HAUTE", "CHERCHER_TEMOIN_INDEPENDANT"),
    "NON_ETABLIE": (3, "NORMALE", "COLLECTER_PREMIERE_OBSERVATION_TRACABLE"),
    "ETAYEE_SANS_CONTRE_EXEMPLE_OBSERVE": (3, "NORMALE", "CHERCHER_CONTRE_EXEMPLE"),
}

_ACTIONS = {
    "RESOUDRE_DESACCORD",
    "OBTENIR_TEMOIN_INDEPENDANT",
    "CHERCHER_CONTRE_EXEMPLE",
    "VERIFIER_SOURCE",
    "ANNOTATION_HUMAINE",
    "DISCRIMINER_HYPOTHESES",
    "REEXAMINER_CONTRE_EXEMPLES_ET_REPLIQUER",
    "OBTENIR_DECISION_HUMAINE_TRACEABLE",
    "COLLECTER_PREMIERE_OBSERVATION_TRACABLE",
}

class ErreurP106(ValueError):
    """Entrée ou plan d'expérience non conforme."""

def _liste(valeur, champ):
    if not isinstance(valeur, list) or any(not isinstance(x, str) or not x.strip() for x in valeur):
        raise ErreurP106(f"{champ}_doit_etre_une_liste_de_textes_non_vides")
    return valeur

def _diagnostics_valides(diagnostics):
    if not isinstance(diagnostics, list) or not diagnostics:
        raise ErreurP106("diagnostics_requis")
    vus = set()
    resultat = {}
    for d in diagnostics:
        if not isinstance(d, dict):
            raise ErreurP106("diagnostic_invalide")
        hid, partition, statut = d.get("hypothese_id"), d.get("partition"), d.get("statut")
        if not all(isinstance(x, str) and x.strip() for x in (hid, partition, statut)):
            raise ErreurP106("identifiant_partition_statut_requis")
        if partition not in ("VALIDATION", "TEST"):
            raise ErreurP106("partition_diagnostic_invalide")
        if statut not in _PRIORITES:
            raise ErreurP106("statut_diagnostic_inconnu")
        cle = (hid, partition)
        if cle in vus:
            raise ErreurP106("diagnostic_duplique")
        vus.add(cle)
        groupes_pour = _liste(d.get("groupes_pour_deja_utilises", []), "groupes_pour")
        groupes_contre = _liste(d.get("groupes_contre_deja_utilises", []), "groupes_contre")
        refs = _liste(d.get("references_deja_utilisees", []), "references")
        resultat[cle] = {
            "statut": statut,
            "groupes": set(groupes_pour + groupes_contre),
            "references": set(refs),
        }
    return resultat

def prioriser_experiences(diagnostics, experiences):
    """Retourne des plans triés, sans modifier les entrées ni les données d'évaluation."""
    diag = _diagnostics_valides(diagnostics)
    if not isinstance(experiences, list):
        raise ErreurP106("experiences_doit_etre_une_liste")
    ids = set()
    sorties = []
    for brut in experiences:
        if not isinstance(brut, dict):
            raise ErreurP106("experience_invalide")
        p = deepcopy(brut)
        pid = p.get("id")
        if not isinstance(pid, str) or not pid.strip() or pid in ids:
            raise ErreurP106("identifiant_experience_absent_ou_duplique")
        ids.add(pid)
        action, partition = p.get("action"), p.get("partition")
        if action not in _ACTIONS:
            raise ErreurP106("action_inconnue")
        if partition not in ("VALIDATION", "TEST"):
            raise ErreurP106("partition_experience_invalide")
        cibles = _liste(p.get("hypotheses_cibles"), "hypotheses_cibles")
        if not cibles:
            raise ErreurP106("au_moins_une_hypothese_cible_requise")
        forme = p.get("forme_proposee")
        if not isinstance(forme, str) or not forme.strip():
            raise ErreurP106("forme_proposee_requise")
        if p.get("alimente_induction") is True:
            raise ErreurP106("evaluation_interdite_comme_donnee_induction")
        for hid in cibles:
            if (hid, partition) not in diag:
                raise ErreurP106("diagnostic_cible_absent_pour_partition")
        refs_prevues = _liste(p.get("references_prevues", []), "references_prevues")
        groupe = p.get("groupe_source_a_obtenir")
        if groupe is not None and (not isinstance(groupe, str) or not groupe.strip()):
            raise ErreurP106("groupe_source_invalide")
        if action in ("OBTENIR_TEMOIN_INDEPENDANT", "CHERCHER_TEMOIN_INDEPENDANT"):
            if not groupe:
                raise ErreurP106("groupe_source_independant_requis")
            if any(groupe in diag[(hid, partition)]["groupes"] for hid in cibles):
                raise ErreurP106("groupe_source_deja_utilise_non_independant")
        if any(ref in diag[(hid, partition)]["references"] for hid in cibles for ref in refs_prevues):
            raise ErreurP106("reference_deja_utilisee")
        discriminant = False
        if action == "DISCRIMINER_HYPOTHESES":
            predictions = p.get("predictions")
            if not isinstance(predictions, list) or len(predictions) < 2:
                raise ErreurP106("deux_predictions_au_minimum_requises")
            if {x.get("hypothese_id") for x in predictions if isinstance(x, dict)} != set(cibles):
                raise ErreurP106("predictions_doivent_couvrir_exactement_les_hypotheses_cibles")
            attendus = []
            for x in predictions:
                if not isinstance(x, dict) or not isinstance(x.get("resultat_attendu"), str) or not x["resultat_attendu"].strip():
                    raise ErreurP106("resultat_attendu_invalide")
                attendus.append(x["resultat_attendu"])
            discriminant = len(set(attendus)) >= 2
            if not discriminant:
                raise ErreurP106("predictions_identiques_non_discriminantes")
        priorites = [_PRIORITES[diag[(hid, partition)]["statut"]] for hid in cibles]
        rang = min(x[0] for x in priorites)
        niveaux = [x[1] for x in priorites if x[0] == rang]
        motifs = sorted({diag[(hid, partition)]["statut"] for hid in cibles})
        sorties.append({
            "id": pid,
            "rang_priorite": rang,
            "niveau_priorite": niveaux[0],
            "action_proposee": action,
            "partition": partition,
            "hypotheses_cibles": cibles,
            "forme_proposee": forme,
            "motifs_diagnostic": motifs,
            "potentiel_discriminant": discriminant,
            "groupe_source_a_obtenir": groupe,
            "references_prevues": refs_prevues,
            "test_reste_evaluation_seulement": partition == "TEST",
            "alimente_induction": False,
            "resultat_non_garanti": True,
            "decision_automatique": None,
        })
    sorties.sort(key=lambda x: (x["rang_priorite"], x["id"]))
    return {
        "schema": SCHEMA,
        "experiences_proposees": len(sorties),
        "experiences_classees": sorties,
        "regle_de_tri": "PRIORITE_EPISTEMIQUE_PUIS_IDENTIFIANT_LEXICOGRAPHIQUE",
        "probabilite_ou_gain_informationnel_calcules": False,
        "test_jamais_utilise_pour_induction": True,
        "promotion_automatique_hypothese": False,
        "entrees_modifiees": False,
        "qualification": "AIDE_TRANSPARENTE_A_LA_PRIORISATION_EXPERIMENTALE_NON_PREDICTIVE",
    }
