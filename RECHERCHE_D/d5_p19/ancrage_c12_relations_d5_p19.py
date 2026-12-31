# -*- coding: utf-8 -*-
"""D5-P19 — ancrage vérifiable des relations P17 dans la situation C12.

P19 impose un contrat explicite entre les observations relationnelles évaluées
par P17 et les fragments réellement présents dans la situation C12. Il ne
déduit pas cette correspondance et ne prétend pas en vérifier le sens.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json

from orchestration_cognitive_d5_p18 import (
    ErreurOrchestrationP18,
    ResultatOrchestrationP18,
    _verifier_composants,
    orchestrer_situation_relationnelle,
)


class ErreurAncrageP19(ValueError):
    """Ancrage de relation absent, ambigu ou incompatible."""


@dataclass(frozen=True)
class ResultatAncrageP19:
    statut_ancrage: str
    empreinte_ancrage: str
    fragment_source: str | None
    fragment_cible: str | None
    orchestration_p18: ResultatOrchestrationP18 | None
    reponse_c12: dict
    raisons: tuple[str, ...]


def _empreinte(objet: dict) -> str:
    brut = json.dumps(
        objet, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(brut).hexdigest()


def _extraire_predicats_situes(situation) -> dict[str, list[tuple[str, tuple[str, ...]]]]:
    resultat: dict[str, list[tuple[str, tuple[str, ...]]]] = {}
    for element in getattr(situation, "predicats_situes", ()):
        predicat = element.get("predicat")
        fragment = element.get("fragment")
        if (
            isinstance(predicat, tuple)
            and len(predicat) == 2
            and isinstance(predicat[0], str)
            and isinstance(predicat[1], tuple)
            and isinstance(fragment, str)
        ):
            resultat.setdefault(fragment, []).append(predicat)
    return resultat


def _valider_ancrage(situation, gauche, droite, ancrage: dict):
    if not isinstance(ancrage, dict):
        return "INDETERMINE", None, None, (
            "ancrage explicite source/cible absent",
        )
    attendus = {"fragment_source", "fragment_cible", "justification"}
    if set(ancrage) != attendus:
        return "INDETERMINE", None, None, (
            "schema_ancrage_incomplet_ou_inattendu",
        )

    source = ancrage.get("fragment_source")
    cible = ancrage.get("fragment_cible")
    justification = ancrage.get("justification")
    if any(not isinstance(x, str) or not x.strip() for x in (source, cible, justification)):
        return "INDETERMINE", None, None, ("fragment_ou_justification_vide",)
    if source == cible:
        return "REFUS", source, cible, (
            "un_meme_fragment_ne_peut_pas_ancrer_source_et_cible",
        )

    predicats = _extraire_predicats_situes(situation)
    if source not in predicats or cible not in predicats:
        return "INDETERMINE", source, cible, (
            "fragment_source_ou_cible_absent_de_la_situation_C12",
        )
    if len(predicats[source]) != 1 or len(predicats[cible]) != 1:
        return "REFUS", source, cible, (
            "fragment_associe_a_plusieurs_lectures_de_predicat",
        )

    pred_source = predicats[source][0]
    pred_cible = predicats[cible][0]
    if pred_source[0] != gauche.predicat:
        return "REFUS", source, cible, (
            "predicat_source_de_l_ancrage_different_de_l_observation_P17",
        )
    if pred_cible[0] != droite.predicat:
        return "REFUS", source, cible, (
            "predicat_cible_de_l_ancrage_different_de_l_observation_P17",
        )
    if len(pred_source[1]) != len(gauche.roles):
        return "REFUS", source, cible, (
            "arite_source_differente_du_nombre_de_roles_P17",
        )
    if len(pred_cible[1]) != len(droite.roles):
        return "REFUS", source, cible, (
            "arite_cible_differente_du_nombre_de_roles_P17",
        )
    return "OK", source, cible, (
        "fragments_exacts_retrouves_dans_C12",
        "predicats_et_arites_coherents",
        "correspondance_declaree_non_inferree",
        "justification_humaine_conservee",
    )


def orchestrer_avec_ancrage_C12(
    e1, e6, e7, moteur_c12, situation, relation_gauche, relation_droite,
    ancrage_situation: dict,
    *,
    seuil=0.62,
    marge_minimale=0.12,
    cycle="D5-P19",
) -> ResultatAncrageP19:
    """Valide l'ancrage C12 avant de permettre la proposition P18/E6.

    L'opérateur doit fournir le fragment exact qui soutient chaque observation
    source/cible et une justification. P19 compare les prédicats et leur arité;
    il ne décide pas que les extraits sont sémantiquement vrais.
    """
    _verifier_composants(e1, e6, e7, moteur_c12)
    if not hasattr(situation, "predicats_situes"):
        raise ErreurAncrageP19("situation structurée C12 requise")

    statut, fragment_source, fragment_cible, raisons = _valider_ancrage(
        situation, relation_gauche, relation_droite, ancrage_situation
    )
    donnees = {
        "situation": str(getattr(situation, "identifiant", "")),
        "fragment_source": fragment_source,
        "fragment_cible": fragment_cible,
        "justification": (
            ancrage_situation.get("justification")
            if isinstance(ancrage_situation, dict) else None
        ),
        "statut": statut,
    }
    fingerprint = _empreinte(donnees)

    if statut != "OK":
        # C12 peut fournir sa réponse, mais P17/E6 ne sont pas exécutés :
        # aucune relation non ancrée ne peut devenir proposition d'arbitrage.
        reponse = moteur_c12.repondre(situation)
        return ResultatAncrageP19(
            statut, fingerprint, fragment_source, fragment_cible,
            None, reponse, tuple(raisons) + (
                "proposition_E6_bloquee_par_ancrage_invalide",
            ),
        )

    resultat = orchestrer_situation_relationnelle(
        e1, e6, e7, moteur_c12, situation, relation_gauche, relation_droite,
        seuil=seuil, marge_minimale=marge_minimale, cycle=cycle,
    )

    did = resultat.proposition_e6_id
    if did is not None:
        decision = e6.consulter(did)
        contexte = decision.get("contexte") or ""
        marqueur = "D5-P19-ANCRAGE=" + fingerprint
        marqueur_existant = "D5-P19-ANCRAGE="
        if marqueur_existant in contexte and marqueur not in contexte:
            return ResultatAncrageP19(
                "REFUS", fingerprint, fragment_source, fragment_cible,
                None, resultat.reponse_c12,
                (
                    "proposition_E6_deja_liee_a_un_autre_ancrage",
                    "aucune_reaffectation_ou_ecrasement_de_l_historique",
                ),
            )
        if marqueur not in contexte:
            justification = ancrage_situation["justification"].strip()
            contexte = (
                contexte
                + f"; D5-P19-ANCRAGE={fingerprint}"
                + f"; fragment_source={fragment_source}"
                + f"; fragment_cible={fragment_cible}"
                + f"; justification_ancrage={justification}"
            )
            e6.reviser_decision(
                did,
                motif="P19 : ajout de la liaison explicite aux fragments C12",
                source="MEC-LLM D5-P19 / contrôle d'ancrage",
                contexte=contexte,
            )
            raisons = tuple(raisons) + (
                "ancrage_source_cible_ajoute_a_l_historique_E6",
            )
        else:
            raisons = tuple(raisons) + (
                "ancrage_E6_identique_reutilise_sans_revision",
            )
    return ResultatAncrageP19(
        "OK", fingerprint, fragment_source, fragment_cible,
        resultat, resultat.reponse_c12, tuple(raisons),
    )
