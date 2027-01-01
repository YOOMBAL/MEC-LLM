# -*- coding: utf-8 -*-
"""D5-P42 — négation explicite des clitiques COD au passé composé.

P42 reconnaît uniquement :
DET + sujet + ne/n + clitique COD + a/ont + pas/point + participe.

La résolution du COD, l'accord du participe et l'accord a/ont restent délégués
à P40 sur une phrase technique positive. P42 restitue ensuite la phrase et la
polarité négatives avec les offsets d'origine.
"""
from __future__ import annotations

from dataclasses import replace
import re
from typing import Mapping, Sequence

from parseur_francais_prudent_d5_p22 import (
    EntreeEntiteP22,
    EntreeVerbeP22,
    normaliser_forme_verbale,
    tokeniser,
)
from resolution_pronom_objet_p35 import (
    ContexteAnaphoriqueP35,
    ResultatResolutionP35,
)
from resolution_pronom_compose_p40 import (
    EntreeParticipePasseP40,
    resoudre_pronom_objet_passe_compose_p40,
)


def _resultat(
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


def resoudre_pronom_objet_passe_compose_negatif_p42(
    texte: str,
    contexte: ContexteAnaphoriqueP35,
    lexique_entites: Mapping[
        str, EntreeEntiteP22 | Sequence[EntreeEntiteP22]
    ],
    lexique_verbes: Sequence[EntreeVerbeP22],
    lexique_participes: Sequence[EntreeParticipePasseP40],
) -> ResultatResolutionP35:
    """Résout la négation « ne le/la/les/l'a pas/point/jamais/plus + participe ».

    La négation est reconnue uniquement dans l'ordre grammatical déclaré.
    Aucune négation n'est déplacée ou inférée. La polarité négative est
    restituée dans la proposition passée au pont P36.
    """
    if not isinstance(texte, str) or not texte.strip():
        return _resultat("INDETERMINE", texte or "", ("phrase_vide",))
    if not isinstance(contexte, ContexteAnaphoriqueP35):
        raise ValueError("contexte_anaphorique_P35_requis")

    phrases = [
        x.strip()
        for x in re.split(r"(?<=[.!?])\s+", texte.strip())
        if x.strip()
    ]
    if len(phrases) != 1:
        return _resultat(
            "AMBIGU", texte,
            ("plusieurs_phrases_dans_un_seul_appel",),
        )
    phrase = phrases[0]
    offset_global = texte.find(phrase)
    jetons = tokeniser(phrase)
    if len(jetons) < 7:
        return _resultat(
            "INDETERMINE", texte,
            ("structure_negative_insuffisante",),
        )

    negation_avant, clitique, auxiliaire, negation_apres, participe = jetons[-5:]
    if negation_avant.normalise not in {"ne", "n"}:
        return _resultat(
            "INDETERMINE", texte,
            ("marqueur_ne_ou_n_avant_clitique_requis",),
        )
    if negation_apres.normalise not in {"pas", "point", "jamais", "plus"}:
        return _resultat(
            "INDETERMINE", texte,
            ("marqueur_pas_ou_point_apres_auxiliaire_requis",),
        )
    if clitique.normalise not in {"le", "la", "les", "l"}:
        return _resultat(
            "INDETERMINE", texte,
            ("clitique_COD_le_la_les_l_attendu",),
        )
    if auxiliaire.normalise not in {"a", "ont"}:
        return _resultat(
            "INDETERMINE", texte,
            ("auxiliaire_avoir_a_ou_ont_attendu",),
            pronom=clitique.surface,
        )

    if not phrase[negation_avant.fin:clitique.debut].isspace():
        return _resultat(
            "INDETERMINE", texte,
            ("espace_ne_clitique_invalide",),
            pronom=clitique.surface,
        )
    if not phrase[auxiliaire.fin:negation_apres.debut].isspace():
        return _resultat(
            "INDETERMINE", texte,
            ("espace_auxiliaire_negation_invalide",),
            pronom=clitique.surface,
        )
    if not phrase[negation_apres.fin:participe.debut].isspace():
        return _resultat(
            "INDETERMINE", texte,
            ("espace_negation_participe_invalide",),
            pronom=clitique.surface,
        )

    segment_clitique = phrase[clitique.debut:auxiliaire.debut]
    est_elide = clitique.normalise == "l"
    if est_elide:
        if segment_clitique.casefold() not in {"l'", "l’"}:
            return _resultat(
                "INDETERMINE", texte,
                ("apostrophe_elision_absente_ou_espace_interdit",),
                pronom=clitique.surface,
            )
    elif (
        segment_clitique.strip().casefold() != clitique.surface.casefold()
        or not segment_clitique[len(clitique.surface):].isspace()
    ):
        return _resultat(
            "INDETERMINE", texte,
            ("separation_clitique_auxiliaire_invalide",),
            pronom=clitique.surface,
        )

    # Toute négation supplémentaire ou tout marqueur déplacé hors du patron
    # est refusé plutôt que retiré par une normalisation permissive.
    marqueurs = {"ne", "n", "pas", "point", "jamais", "plus"}
    if any(t.normalise in marqueurs for t in jetons[:-5]):
        return _resultat(
            "INDETERMINE", texte,
            ("negation_multiple_ou_mal_placee",),
            pronom=clitique.surface,
        )

    participes = tuple(
        e for e in lexique_participes
        if isinstance(e, EntreeParticipePasseP40)
        and normaliser_forme_verbale(e.forme)
        == normaliser_forme_verbale(participe.surface)
    )
    if not participes:
        return _resultat(
            "INDETERMINE", texte,
            ("participe_passe_absent_du_lexique_P40",),
            pronom=clitique.surface,
        )
    if len(participes) != 1:
        return _resultat(
            "AMBIGU", texte,
            ("participe_passe_associe_a_plusieurs_entrees_P40",),
            pronom=clitique.surface,
        )

    # P40 attend encore le patron composé « clitique + a/ont + participe ».
    # On retire seulement « ne/n » et le marqueur négatif final, sans toucher aux formes
    # lexicales ni à l'auxiliaire. Le texte source négatif sera restauré après.
    prefixe = phrase[:negation_avant.debut]
    synthetique = (
        prefixe
        + phrase[clitique.debut:auxiliaire.fin]
        + phrase[negation_apres.fin:]
    )
    resolution = resoudre_pronom_objet_passe_compose_p40(
        synthetique, contexte, lexique_entites, lexique_verbes,
        lexique_participes,
    )
    if resolution.statut != "CANDIDAT_A_VALIDER" or resolution.proposition is None:
        return replace(
            resolution,
            texte_original=texte,
            pronom=clitique.surface,
            raisons=resolution.raisons + (
                "negation_P42_reconnue_mais_resolution_P40_non_validee",
            ),
        )

    proposition = resolution.proposition
    agents = tuple(a for a in proposition.arguments if a.role == "agent")
    patients = tuple(a for a in proposition.arguments if a.role == "patient")
    if len(agents) != 1 or len(patients) != 1:
        return _resultat(
            "INDETERMINE", texte,
            ("roles_agent_patient_non_uniques_apres_P40",),
            resultat_p22=resolution.resultat_p22,
            pronom=clitique.surface,
            antecedent=resolution.antecedent,
            compatibles=resolution.mentions_compatibles,
        )

    debut_agent = jetons[1].debut
    fin_agent = negation_avant.debut
    surface_agent = phrase[debut_agent:fin_agent].rstrip()
    # Les offsets de l'agent excluent le blanc précédent « ne/n ».
    fin_agent = debut_agent + len(surface_agent)
    agent = replace(
        agents[0],
        surface=surface_agent,
        debut=offset_global + debut_agent,
        fin=offset_global + fin_agent,
    )
    fin_clitique = auxiliaire.debut if est_elide else clitique.fin
    patient = replace(
        patients[0],
        surface=phrase[clitique.debut:fin_clitique],
        debut=offset_global + clitique.debut,
        fin=offset_global + fin_clitique,
    )
    proposition = replace(
        proposition,
        arguments=(agent, patient),
        polarite="negative",
        texte_source=texte,
        debut_source=offset_global,
        fin_source=offset_global + len(phrase.rstrip(" .!?;:")),
        fragment_source=texte,
        justification=proposition.justification + (
            "negation_ne_ou_n_pas_ou_point_explicitement_reconnue",
            "polarite_negative_restituee_depuis_la_phrase_originale",
            "accord_COD_et_auxiliaire_verifies_par_P40",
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
            "clitique_COD_negatif_resolu_par_antecedent_unique",
            "polarite_negative_conservee",
            "accords_grammaticaux_verifies_par_P40",
            "aucune_persistance_E1_ni_label_humain_cree",
        ),
    )
