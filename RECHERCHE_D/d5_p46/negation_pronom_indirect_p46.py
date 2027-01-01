# -*- coding: utf-8 -*-
"""D5-P46 — négation des pronoms indirects « lui / leur ».

Patron : DET + sujet + ne/n + lui/leur + verbe dative lexicalisé + pas/point/jamais/plus.

P46 retire uniquement les marqueurs négatifs, délègue la résolution et l'accord
à P45, puis restaure la phrase source, ses offsets et la polarité négative.
Le rôle « destinataire » demeure inchangé.
"""
from __future__ import annotations

from dataclasses import replace
import re
from typing import Mapping, Sequence

from parseur_francais_prudent_d5_p22 import EntreeEntiteP22, tokeniser
from resolution_pronom_objet_p35 import ContexteAnaphoriqueP35, ResultatResolutionP35
from pronoms_indirects_lui_leur_p45 import (
    EntreeVerbeDativeP45,
    resoudre_pronom_indirect_lui_leur_p45,
)


def _refus(
    statut: str,
    texte: str,
    raisons: tuple[str, ...],
    *,
    pronom=None,
    resultat_p22=None,
    antecedent=None,
    compatibles=(),
) -> ResultatResolutionP35:
    return ResultatResolutionP35(
        statut, None, resultat_p22, pronom, antecedent,
        tuple(compatibles), texte, raisons,
    )


def resoudre_pronom_indirect_negatif_p46(
    texte: str,
    contexte: ContexteAnaphoriqueP35,
    lexique_entites: Mapping[str, EntreeEntiteP22 | Sequence[EntreeEntiteP22]],
    lexique_verbes_datifs: Sequence[EntreeVerbeDativeP45],
) -> ResultatResolutionP35:
    """Résout « ne lui/leur VERBE pas/point/jamais/plus »."""

    if not isinstance(texte, str) or not texte.strip():
        return _refus("INDETERMINE", texte or "", ("phrase_vide",))
    if not isinstance(contexte, ContexteAnaphoriqueP35):
        raise ValueError("contexte_anaphorique_P35_requis")

    phrases = [
        x.strip()
        for x in re.split(r"(?<=[.!?])\s+", texte.strip())
        if x.strip()
    ]
    if len(phrases) != 1:
        return _refus("AMBIGU", texte, ("plusieurs_phrases_dans_un_seul_appel",))
    phrase = phrases[0]
    offset = texte.find(phrase)
    jetons = tokeniser(phrase)
    if len(jetons) < 6:
        return _refus("INDETERMINE", texte, ("structure_negative_dative_insuffisante",))

    ne_token, clitique, verbe_token, marqueur = jetons[-4:]
    if ne_token.normalise not in {"ne", "n"}:
        return _refus("INDETERMINE", texte, ("marqueur_ne_ou_n_requis",))
    if clitique.normalise not in {"lui", "leur"}:
        return _refus("INDETERMINE", texte, ("pronom_indirect_lui_ou_leur_requis",))
    if marqueur.normalise not in {"pas", "point", "jamais", "plus"}:
        return _refus("INDETERMINE", texte, ("marqueur_negatif_final_non_reconnu",), pronom=clitique.surface)
    if not phrase[ne_token.fin:clitique.debut].isspace():
        return _refus("INDETERMINE", texte, ("espace_ne_clitique_invalide",), pronom=clitique.surface)
    if not phrase[clitique.fin:verbe_token.debut].isspace():
        return _refus("INDETERMINE", texte, ("espace_clitique_verbe_invalide",), pronom=clitique.surface)
    if not phrase[verbe_token.fin:marqueur.debut].isspace():
        return _refus("INDETERMINE", texte, ("espace_verbe_marqueur_invalide",), pronom=clitique.surface)
    marqueurs = {"ne", "n", "pas", "point", "jamais", "plus"}
    if any(t.normalise in marqueurs for t in jetons[:-4]):
        return _refus("INDETERMINE", texte, ("negation_multiple_ou_mal_placee",), pronom=clitique.surface)

    # On ne supprime que les deux marqueurs négatifs ; le clitique et le verbe
    # dative restent exactement dans leur ordre d'origine.
    synthetique = (
        phrase[:ne_token.debut]
        + phrase[clitique.debut:verbe_token.fin]
        + phrase[marqueur.fin:]
    )
    resolution = resoudre_pronom_indirect_lui_leur_p45(
        synthetique, contexte, lexique_entites, lexique_verbes_datifs
    )
    if resolution.statut != "CANDIDAT_A_VALIDER" or resolution.proposition is None:
        return replace(
            resolution,
            texte_original=texte,
            pronom=clitique.surface,
            raisons=resolution.raisons + (
                "negation_P46_reconnue_mais_resolution_P45_non_validee",
            ),
        )

    proposition = resolution.proposition
    agents = tuple(a for a in proposition.arguments if a.role == "agent")
    destinataires = tuple(a for a in proposition.arguments if a.role == "destinataire")
    if len(agents) != 1 or len(destinataires) != 1:
        return _refus(
            "INDETERMINE", texte,
            ("roles_agent_destinataire_non_uniques_apres_P45",),
            resultat_p22=resolution.resultat_p22,
            pronom=clitique.surface,
            antecedent=resolution.antecedent,
            compatibles=resolution.mentions_compatibles,
        )
    destinataire = replace(
        destinataires[0],
        surface=clitique.surface,
        debut=offset + clitique.debut,
        fin=offset + clitique.fin,
    )
    proposition = replace(
        proposition,
        arguments=(agents[0], destinataire),
        polarite="negative",
        texte_source=texte,
        debut_source=offset,
        fin_source=offset + len(phrase.rstrip(" .!?;:")),
        fragment_source=texte,
        justification=proposition.justification + (
            "negation_ne_ou_n_pas_point_jamais_plus_reconnue",
            "polarite_negative_restituee_depuis_phrase_originale",
            "role_destinataire_conserve_apres_P45",
            "phrase_source_et_offsets_originaux_conserves",
        ),
    )
    return ResultatResolutionP35(
        "CANDIDAT_A_VALIDER",
        proposition,
        resolution.resultat_p22,
        clitique.surface,
        resolution.antecedent,
        resolution.mentions_compatibles,
        texte,
        (
            "pronom_indirect_negatif_resolu_par_antecedent_unique",
            "polarite_negative_conservee",
            "roles_agent_destinataire_non_relabelises",
            "aucune_persistance_E1_ni_label_humain_cree",
        ),
    )
