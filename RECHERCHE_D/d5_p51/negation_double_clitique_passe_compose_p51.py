# -*- coding: utf-8 -*-
"""D5-P51 — négation des doubles clitiques COD + COI au passé composé.

Patron :
    DET + sujet + ne/n + COD(le/la/les) + COI(lui/leur)
    + a/ont + pas/point/jamais/plus + participe

P51 normalise uniquement les deux marqueurs négatifs et délègue entièrement
les deux antécédents, l'accord COD/participe et l'accord sujet/auxiliaire à
P50 -> P40/P47. Il restaure ensuite l'original, les offsets et la polarité.
"""
from __future__ import annotations

from dataclasses import replace
import re

from parseur_francais_prudent_d5_p22 import tokeniser
from resolution_pronom_objet_p35 import ContexteAnaphoriqueP35
from double_clitique_cod_coi_p48 import ResultatDoublePronomP48
from double_clitique_passe_compose_p50 import (
    resoudre_double_clitique_passe_compose_p50,
)


def est_double_clitique_negatif_passe_compose_p51(texte: str) -> bool:
    """Détecte ne/n + COD + COI + a/ont + marqueur négatif + participe."""
    if not isinstance(texte, str) or not texte.strip():
        return False
    try:
        phrases = [
            x.strip() for x in re.split(r"(?<=[.!?])\s+", texte.strip()) if x.strip()
        ]
        if len(phrases) != 1:
            return False
        jetons = tokeniser(phrases[0])
    except (TypeError, ValueError):
        return False
    return (
        len(jetons) >= 8
        and jetons[-6].normalise in {"ne", "n"}
        and jetons[-5].normalise in {"le", "la", "les"}
        and jetons[-4].normalise in {"lui", "leur"}
        and jetons[-3].normalise in {"a", "ont"}
        and jetons[-2].normalise in {"pas", "point", "jamais", "plus"}
    )


def _indetermine(texte, raisons, cod=None, coi=None):
    return ResultatDoublePronomP48(
        "INDETERMINE", None, None, None, None, None,
        cod, coi, texte, tuple(raisons),
    )


def resoudre_double_clitique_negatif_passe_compose_p51(
    texte: str,
    contexte_patient: ContexteAnaphoriqueP35,
    contexte_destinataire: ContexteAnaphoriqueP35,
    lexique_entites,
    lexique_verbes,
    lexique_participes_cod,
    lexique_verbes_datifs,
    lexique_participes_datifs,
) -> ResultatDoublePronomP48:
    """Résout un double clitique négatif composé via P50."""
    if not isinstance(texte, str) or not texte.strip():
        return _indetermine(texte or "", ("phrase_vide",))
    if not isinstance(contexte_patient, ContexteAnaphoriqueP35):
        raise ValueError("contexte_patient_P35_requis")
    if not isinstance(contexte_destinataire, ContexteAnaphoriqueP35):
        raise ValueError("contexte_destinataire_P35_requis")

    phrases = [
        x.strip() for x in re.split(r"(?<=[.!?])\s+", texte.strip()) if x.strip()
    ]
    if len(phrases) != 1:
        return ResultatDoublePronomP48(
            "AMBIGU", None, None, None, None, None, None, None,
            texte, ("plusieurs_phrases_dans_un_seul_appel",),
        )
    phrase = phrases[0]
    offset_global = texte.find(phrase)
    jetons = tokeniser(phrase)
    if len(jetons) < 8:
        return _indetermine(texte, ("structure_double_clitique_negative_composee_insuffisante",))

    negation, cod, coi, auxiliaire, marqueur, participe = jetons[-6:]
    if negation.normalise not in {"ne", "n"}:
        return _indetermine(texte, ("marqueur_ne_ou_n_requis",), cod.surface, coi.surface)
    if cod.normalise not in {"le", "la", "les"}:
        return _indetermine(texte, ("clitique_COD_le_la_les_requis",), cod.surface, coi.surface)
    if coi.normalise not in {"lui", "leur"}:
        return _indetermine(texte, ("clitique_COI_lui_leur_requis",), cod.surface, coi.surface)
    if auxiliaire.normalise not in {"a", "ont"}:
        return _indetermine(texte, ("auxiliaire_avoir_a_ou_ont_requis",), cod.surface, coi.surface)
    if marqueur.normalise not in {"pas", "point", "jamais", "plus"}:
        return _indetermine(texte, ("marqueur_negatif_final_non_reconnu",), cod.surface, coi.surface)

    espaces = (
        (negation.fin, cod.debut, "espace_ne_COD_invalide"),
        (cod.fin, coi.debut, "espace_COD_COI_invalide"),
        (coi.fin, auxiliaire.debut, "espace_COI_auxiliaire_invalide"),
        (auxiliaire.fin, marqueur.debut, "espace_auxiliaire_negation_invalide"),
        (marqueur.fin, participe.debut, "espace_negation_participe_invalide"),
    )
    for debut, fin, motif in espaces:
        if not phrase[debut:fin].isspace():
            return _indetermine(texte, (motif,), cod.surface, coi.surface)

    marqueurs = {"ne", "n", "pas", "point", "jamais", "plus"}
    if any(t.normalise in marqueurs for t in jetons[:-6]):
        return _indetermine(
            texte, ("negation_multiple_ou_mal_placee",), cod.surface, coi.surface
        )

    # Retirer seulement ne/n et le marqueur final. Le segment COD/COI/auxiliaire/
    # participe est inchangé : P50 assure les deux résolutions et les accords.
    prefixe = phrase[:negation.debut].rstrip()
    segment_clitiques_aux = phrase[cod.debut:auxiliaire.fin]
    segment_participe = phrase[participe.debut:participe.fin]
    synthetique = (
        prefixe + " " + segment_clitiques_aux + " "
        + segment_participe + phrase[participe.fin:]
    )

    resolution = resoudre_double_clitique_passe_compose_p50(
        synthetique,
        contexte_patient,
        contexte_destinataire,
        lexique_entites,
        lexique_verbes,
        lexique_participes_cod,
        lexique_verbes_datifs,
        lexique_participes_datifs,
    )
    if resolution.statut != "CANDIDAT_A_VALIDER" or resolution.proposition is None:
        return replace(
            resolution,
            texte_original=texte,
            raisons=resolution.raisons + (
                "negation_P51_reconnue_mais_double_resolution_P50_non_validee",
            ),
        )

    proposition = resolution.proposition
    if len(proposition.arguments) != 3:
        return _indetermine(
            texte, ("trois_roles_attendus_apres_P50",), cod.surface, coi.surface
        )
    agent, patient, destinataire = proposition.arguments
    debut_agent = jetons[1].debut
    surface_agent = phrase[debut_agent:negation.debut].rstrip()
    fin_agent = debut_agent + len(surface_agent)
    agent = replace(
        agent,
        surface=surface_agent,
        debut=offset_global + debut_agent,
        fin=offset_global + fin_agent,
    )
    patient = replace(
        patient,
        surface=cod.surface,
        debut=offset_global + cod.debut,
        fin=offset_global + cod.fin,
    )
    destinataire = replace(
        destinataire,
        surface=coi.surface,
        debut=offset_global + coi.debut,
        fin=offset_global + coi.fin,
    )
    proposition = replace(
        proposition,
        arguments=(agent, patient, destinataire),
        polarite="negative",
        texte_source=texte,
        debut_source=offset_global,
        fin_source=offset_global + len(phrase.rstrip(" .!?;:")),
        fragment_source=texte,
        voix="active",
        temps_grammatical="passe_compose",
        justification=proposition.justification + (
            "negation_ne_ou_n_pas_point_jamais_plus_explicitement_reconnue",
            "polarite_negative_restituee_depuis_phrase_originale",
            "accord_COD_participe_verifie_par_P40",
            "accord_sujet_auxiliaire_verifie_par_P40_P47",
            "absence_accord_participe_sur_COI",
            "trois_roles_agent_patient_destinataire_conserves",
            "phrase_originale_et_offsets_COD_COI_recalcules",
            "validation_humaine_requise",
        ),
    )
    return replace(
        resolution,
        proposition=proposition,
        pronom_cod=cod.surface,
        pronom_coi=coi.surface,
        texte_original=texte,
        raisons=resolution.raisons + (
            "double_clitique_negatif_passe_compose_resolu_par_P50",
            "polarite_negative_conservee",
            "aucune_persistance_E1_ni_label_humain_cree",
        ),
    )
