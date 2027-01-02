# -*- coding: utf-8 -*-
"""D5-P103 — comparaison falsifiable d'hypothèses concurrentes."""
from __future__ import annotations

SCHEMA = "MEC-LLM-D5-P103-1"


class ErreurP103(ValueError):
    pass


def _valider_candidat(c):
    if not isinstance(c, dict) or not isinstance(c.get("id"), str) or not c["id"]:
        raise ErreurP103("candidat_invalide")
    condition = c.get("condition")
    if not isinstance(condition, dict) or set(condition) != {"caracteristique", "valeur"}:
        raise ErreurP103("condition_candidate_invalide")
    if not isinstance(condition["caracteristique"], str) or not condition["caracteristique"]:
        raise ErreurP103("caracteristique_invalide")


def _valider_cas(o):
    requis = {"forme", "antecedent_present", "consequent_present", "groupe_source", "reference_preuve"}
    if not isinstance(o, dict) or not requis.issubset(o):
        raise ErreurP103("cas_validation_incomplet")
    if not isinstance(o["forme"], str) or not o["forme"].strip():
        raise ErreurP103("forme_validation_invalide")
    if not isinstance(o["antecedent_present"], bool) or not isinstance(o["consequent_present"], bool):
        raise ErreurP103("valeurs_validation_booleennes_requises")
    if not isinstance(o["groupe_source"], str) or not o["groupe_source"].strip():
        raise ErreurP103("groupe_source_requis")
    if not isinstance(o["reference_preuve"], str) or not o["reference_preuve"].strip():
        raise ErreurP103("reference_preuve_requise")


def comparer_hypotheses(candidats: list[dict], observations: list[dict]) -> dict:
    """Compare des règles déjà proposées; ne crée ni ne modifie aucune hypothèse."""
    if not isinstance(candidats, list) or not candidats:
        raise ErreurP103("liste_candidats_non_vide_requise")
    if not isinstance(observations, list):
        raise ErreurP103("observations_doivent_etre_liste")
    ids = set()
    for c in candidats:
        _valider_candidat(c)
        if c["id"] in ids:
            raise ErreurP103("identifiant_candidat_duplique")
        ids.add(c["id"])
    for o in observations:
        _valider_cas(o)

    # Un cas est pertinent seulement si l'antécédent est présent.
    cas = [o for o in observations if o["antecedent_present"]]
    resultats = []
    predictions = {}
    for c in candidats:
        cond = c["condition"]
        couverts = [o for o in cas if o["forme"].strip().casefold().endswith(str(cond["valeur"]).casefold())
                    ] if cond["caracteristique"] == "finale" else [
                    o for o in cas if o["forme"].strip().casefold().startswith(str(cond["valeur"]).casefold())
                    ] if cond["caracteristique"] == "initiale" else []
        pred = {o["reference_preuve"]: o["reference_preuve"] for o in couverts}
        predictions[c["id"]] = {o["reference_preuve"] for o in couverts}
        hits = sum(o["consequent_present"] for o in couverts)
        false = len(couverts) - hits
        resultats.append({
            "candidat_id": c["id"], "cas_couverts": len(couverts),
            "temoins": hits, "contre_exemples": false,
            "precision_observee": hits / len(couverts) if couverts else None,
            "groupes_sources_couverts": sorted({o["groupe_source"] for o in couverts}),
            "statut": "NON_EVALUABLE" if not couverts else
                      "CONTREDIT" if false else "AUCUN_CONTRE_EXEMPLE_OBSERVE_NON_VALIDE",
        })

    desaccords = []
    for i, a in enumerate(candidats):
        for b in candidats[i + 1:]:
            pa, pb = predictions[a["id"]], predictions[b["id"]]
            if pa != pb:
                desaccords.append({
                    "candidats": [a["id"], b["id"]],
                    "references_couvertes_uniquement_par_premier": sorted(pa - pb),
                    "references_couvertes_uniquement_par_second": sorted(pb - pa),
                    "statut": "DESACCORD_DE_COUVERTURE_A_EXAMINER",
                })
    # Pas de classement global : couverture différente = populations comparées différentes.
    return {
        "schema": SCHEMA,
        "nombre_candidats": len(candidats),
        "nombre_cas_validation": len(cas),
        "resultats": resultats,
        "desaccords": desaccords,
        "classement_automatique": None,
        "decision_humaine_requise": True,
        "validation_utilisee_pour_induction": False,
        "aucune_promotion_automatique": True,
        "limite": "Seules les conditions orthographiques initiale/finale sont interprétées ici; les autres sont non couvertes.",
    }
