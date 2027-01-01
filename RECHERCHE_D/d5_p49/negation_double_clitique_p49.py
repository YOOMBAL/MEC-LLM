# -*- coding: utf-8 -*-
"""D5-P49 — négation des doubles clitiques COD + COI.

Patron accepté :
    DET + sujet + ne/n + le/la/les + lui/leur + verbe + pas/point/jamais/plus

P49 retire seulement les marqueurs de négation pour déléguer les deux
antécédents, les identités et les rôles à P48. Il restaure ensuite l'extrait
original, les offsets des deux clitiques et la polarité négative.

Temps simples actifs seulement. Aucun choix par récence.
"""
from __future__ import annotations

from dataclasses import replace
import re

from parseur_francais_prudent_d5_p22 import tokeniser
from resolution_pronom_objet_p35 import ContexteAnaphoriqueP35
from double_clitique_cod_coi_p48 import (
    ResultatDoublePronomP48,
    resoudre_double_clitique_agent_patient_destinataire_p48,
)


def est_double_clitique_negatif_p49(texte: str) -> bool:
    """Détecte un suffixe ne/n + COD + COI + verbe + marqueur négatif."""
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
        len(jetons) >= 7
        and jetons[-5].normalise in {"ne", "n"}
        and jetons[-4].normalise in {"le", "la", "les"}
        and jetons[-3].normalise in {"lui", "leur"}
        and jetons[-1].normalise in {"pas", "point", "jamais", "plus"}
    )


def resoudre_double_clitique_negatif_p49(
    texte: str,
    contexte_patient: ContexteAnaphoriqueP35,
    contexte_destinataire: ContexteAnaphoriqueP35,
    lexique_entites,
    lexique_verbes,
    lexique_verbes_datifs,
) -> ResultatDoublePronomP48:
    """Résout le double clitique négatif en préservant les trois rôles."""
    if not isinstance(texte, str) or not texte.strip():
        return ResultatDoublePronomP48(
            "INDETERMINE", None, None, None, None, None, None, None,
            texte or "", ("phrase_vide",),
        )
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
    if len(jetons) < 7:
        return ResultatDoublePronomP48(
            "INDETERMINE", None, None, None, None, None, None, None,
            texte, ("structure_double_clitique_negative_insuffisante",),
        )

    negation, cod, coi, verbe, marqueur = jetons[-5:]
    if negation.normalise not in {"ne", "n"}:
        return ResultatDoublePronomP48(
            "INDETERMINE", None, None, None, None, None, cod.surface, coi.surface,
            texte, ("marqueur_ne_ou_n_requis",),
        )
    if cod.normalise not in {"le", "la", "les"}:
        return ResultatDoublePronomP48(
            "INDETERMINE", None, None, None, None, None, cod.surface, coi.surface,
            texte, ("clitique_COD_le_la_les_requis",),
        )
    if coi.normalise not in {"lui", "leur"}:
        return ResultatDoublePronomP48(
            "INDETERMINE", None, None, None, None, None, cod.surface, coi.surface,
            texte, ("clitique_COI_lui_leur_requis",),
        )
    if marqueur.normalise not in {"pas", "point", "jamais", "plus"}:
        return ResultatDoublePronomP48(
            "INDETERMINE", None, None, None, None, None, cod.surface, coi.surface,
            texte, ("marqueur_negatif_final_non_reconnu",),
        )

    if not phrase[negation.fin:cod.debut].isspace():
        return ResultatDoublePronomP48(
            "INDETERMINE", None, None, None, None, None, cod.surface, coi.surface,
            texte, ("espace_negation_COD_invalide",),
        )
    if not phrase[cod.fin:coi.debut].isspace():
        return ResultatDoublePronomP48(
            "INDETERMINE", None, None, None, None, None, cod.surface, coi.surface,
            texte, ("espace_COD_COI_invalide",),
        )
    if not phrase[coi.fin:verbe.debut].isspace():
        return ResultatDoublePronomP48(
            "INDETERMINE", None, None, None, None, None, cod.surface, coi.surface,
            texte, ("espace_COI_verbe_invalide",),
        )
    if not phrase[verbe.fin:marqueur.debut].isspace():
        return ResultatDoublePronomP48(
            "INDETERMINE", None, None, None, None, None, cod.surface, coi.surface,
            texte, ("espace_verbe_marqueur_invalide",),
        )
    marqueurs = {"ne", "n", "pas", "point", "jamais", "plus"}
    if any(t.normalise in marqueurs for t in jetons[:-5]):
        return ResultatDoublePronomP48(
            "INDETERMINE", None, None, None, None, None, cod.surface, coi.surface,
            texte, ("negation_multiple_ou_mal_placee",),
        )

    # Ne supprimer que ne/n et le marqueur final. Les deux clitiques et le
    # verbe demeurent dans le même ordre et sont analysés par P48.
    synthetique = (
        phrase[:negation.debut]
        + phrase[cod.debut:verbe.fin]
        + phrase[marqueur.fin:]
    )
    resolution = resoudre_double_clitique_agent_patient_destinataire_p48(
        synthetique,
        contexte_patient,
        contexte_destinataire,
        lexique_entites,
        lexique_verbes,
        lexique_verbes_datifs,
    )
    if resolution.statut != "CANDIDAT_A_VALIDER" or resolution.proposition is None:
        return replace(
            resolution,
            texte_original=texte,
            raisons=resolution.raisons + (
                "negation_P49_reconnue_mais_double_resolution_P48_non_validee",
            ),
        )

    proposition = resolution.proposition
    if len(proposition.arguments) != 3:
        return ResultatDoublePronomP48(
            "INDETERMINE", None, resolution.resolution_cod, resolution.resolution_coi,
            resolution.antecedent_patient, resolution.antecedent_destinataire,
            cod.surface, coi.surface, texte,
            ("trois_roles_attendus_apres_P48",),
        )
    agent, patient, destinataire = proposition.arguments
    agent = replace(
        agent,
        debut=offset_global + agent.debut,
        fin=offset_global + agent.fin,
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
        justification=proposition.justification + (
            "negation_ne_ou_n_pas_point_jamais_plus_explicitement_reconnue",
            "polarite_negative_restituee_depuis_phrase_originale",
            "roles_agent_patient_destinataire_conserves",
            "offsets_COD_COI_recalcules_sur_phrase_originale",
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
            "double_clitique_negatif_resolu_par_deux_antecedents_sourcés",
            "polarite_negative_conservee",
            "aucune_persistance_E1_ni_label_humain_cree",
        ),
    )
