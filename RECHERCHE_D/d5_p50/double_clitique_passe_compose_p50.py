# -*- coding: utf-8 -*-
"""D5-P50 — double clitique COD + COI au passé composé actif.

Patron accepté :
    DET + sujet + COD(le/la/les) + COI(lui/leur) + a/ont + participe

P40 résout le COD et contrôle l'accord du participe avec le patient antéposé.
P47 résout le COI et contrôle l'accord du sujet avec a/ont, sans accorder le
participe avec le destinataire. Les deux analyses doivent retrouver le même
agent, le même lemme, le même prédicat et le même temps.

La sortie réutilise le résultat P48 à trois rôles afin que P17/C12/P19 gardent
agent, patient et destinataire sans réduction binaire.
"""
from __future__ import annotations

from dataclasses import replace
import re

from parseur_francais_prudent_d5_p22 import tokeniser
from resolution_pronom_objet_p35 import ContexteAnaphoriqueP35
from resolution_pronom_compose_p40 import (
    EntreeParticipePasseP40,
    resoudre_pronom_objet_passe_compose_p40,
)
from pronoms_indirects_lui_leur_p45 import EntreeVerbeDativeP45
from passe_compose_pronom_indirect_p47 import (
    EntreeParticipeDativeP47,
    resoudre_pronom_indirect_passe_compose_p47,
)
from double_clitique_cod_coi_p48 import ResultatDoublePronomP48


def est_double_clitique_passe_compose_p50(texte: str) -> bool:
    """Détecte COD + COI + a/ont + participe dans une phrase simple."""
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
        len(jetons) >= 6
        and jetons[-4].normalise in {"le", "la", "les"}
        and jetons[-3].normalise in {"lui", "leur"}
        and jetons[-2].normalise in {"a", "ont"}
    )


def resoudre_double_clitique_passe_compose_p50(
    texte: str,
    contexte_patient: ContexteAnaphoriqueP35,
    contexte_destinataire: ContexteAnaphoriqueP35,
    lexique_entites,
    lexique_verbes,
    lexique_participes_cod: tuple[EntreeParticipePasseP40, ...],
    lexique_verbes_datifs: tuple[EntreeVerbeDativeP45, ...],
    lexique_participes_datifs: tuple[EntreeParticipeDativeP47, ...],
) -> ResultatDoublePronomP48:
    """Résout COD/COI composé dans deux contextes, puis assemble trois rôles."""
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
    if len(jetons) < 6:
        return ResultatDoublePronomP48(
            "INDETERMINE", None, None, None, None, None, None, None,
            texte, ("structure_double_clitique_composee_insuffisante",),
        )

    cod, coi, auxiliaire, participe = jetons[-4:]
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
    if auxiliaire.normalise not in {"a", "ont"}:
        return ResultatDoublePronomP48(
            "INDETERMINE", None, None, None, None, None, cod.surface, coi.surface,
            texte, ("auxiliaire_avoir_a_ou_ont_requis",),
        )
    if not phrase[cod.fin:coi.debut].isspace():
        return ResultatDoublePronomP48(
            "INDETERMINE", None, None, None, None, None, cod.surface, coi.surface,
            texte, ("espace_COD_COI_invalide",),
        )
    if not phrase[coi.fin:auxiliaire.debut].isspace():
        return ResultatDoublePronomP48(
            "INDETERMINE", None, None, None, None, None, cod.surface, coi.surface,
            texte, ("espace_COI_auxiliaire_invalide",),
        )
    if not phrase[auxiliaire.fin:participe.debut].isspace():
        return ResultatDoublePronomP48(
            "INDETERMINE", None, None, None, None, None, cod.surface, coi.surface,
            texte, ("espace_auxiliaire_participe_invalide",),
        )
    marqueurs_negatifs = {"ne", "n", "pas", "point", "jamais", "plus"}
    if any(t.normalise in marqueurs_negatifs for t in jetons[:-4]):
        return ResultatDoublePronomP48(
            "INDETERMINE", None, None, None, None, None, cod.surface, coi.surface,
            texte, ("negation_hors_perimetre_P50",),
        )

    # Les deux vues techniques gardent le même sujet et le même verbe :
    # P40 reçoit COD + auxiliaire + participe ; P47 reçoit COI + auxiliaire
    # + participe. Leur résultat final est réuni sans confondre les accords.
    prefixe = phrase[:cod.debut]
    suffixe = phrase[participe.fin:]
    synthetique_cod = (
        prefixe + cod.surface + " " + auxiliaire.surface + " "
        + participe.surface + suffixe
    )
    synthetique_coi = (
        prefixe + coi.surface + " " + auxiliaire.surface + " "
        + participe.surface + suffixe
    )

    resolution_cod = resoudre_pronom_objet_passe_compose_p40(
        synthetique_cod, contexte_patient, lexique_entites,
        lexique_verbes, lexique_participes_cod,
    )
    if resolution_cod.statut != "CANDIDAT_A_VALIDER" or resolution_cod.proposition is None:
        return ResultatDoublePronomP48(
            resolution_cod.statut, None, resolution_cod, None,
            resolution_cod.antecedent, None, cod.surface, coi.surface, texte,
            resolution_cod.raisons + ("resolution_COD_P40_non_validee",),
        )

    resolution_coi = resoudre_pronom_indirect_passe_compose_p47(
        synthetique_coi, contexte_destinataire, lexique_entites,
        lexique_verbes_datifs, lexique_participes_datifs,
    )
    if resolution_coi.statut != "CANDIDAT_A_VALIDER" or resolution_coi.proposition is None:
        return ResultatDoublePronomP48(
            resolution_coi.statut, None, resolution_cod, resolution_coi,
            resolution_cod.antecedent, resolution_coi.antecedent,
            cod.surface, coi.surface, texte,
            resolution_coi.raisons + ("resolution_COI_P47_non_validee",),
        )

    prop_cod = resolution_cod.proposition
    prop_coi = resolution_coi.proposition
    if (
        prop_cod.predicat != prop_coi.predicat
        or prop_cod.lemme_verbal != prop_coi.lemme_verbal
        or prop_cod.temps_grammatical != "passe_compose"
        or prop_coi.temps_grammatical != "passe_compose"
        or prop_cod.polarite != prop_coi.polarite
    ):
        return ResultatDoublePronomP48(
            "REFUS", None, resolution_cod, resolution_coi,
            resolution_cod.antecedent, resolution_coi.antecedent,
            cod.surface, coi.surface,
            texte, ("analyses_COD_COI_composees_non_coherentes",),
        )
    agent_cod, patient_original = prop_cod.arguments
    agent_coi, destinataire_original = prop_coi.arguments
    if agent_cod.identifiant != agent_coi.identifiant:
        return ResultatDoublePronomP48(
            "REFUS", None, resolution_cod, resolution_coi,
            resolution_cod.antecedent, resolution_coi.antecedent,
            cod.surface, coi.surface,
            texte, ("identite_agent_differente_entre_P40_et_P47",),
        )

    patient_id = resolution_cod.antecedent.identifiant_entite
    destinataire_id = resolution_coi.antecedent.identifiant_entite
    agent_id = agent_cod.identifiant
    if len({agent_id, patient_id, destinataire_id}) != 3:
        return ResultatDoublePronomP48(
            "REFUS", None, resolution_cod, resolution_coi,
            resolution_cod.antecedent, resolution_coi.antecedent,
            cod.surface, coi.surface,
            texte, ("identites_agent_patient_destinataire_doit_etre_distinctes",),
        )

    agent = replace(
        agent_cod,
        debut=offset_global + agent_cod.debut,
        fin=offset_global + agent_cod.fin,
    )
    patient = replace(
        patient_original,
        surface=cod.surface,
        debut=offset_global + cod.debut,
        fin=offset_global + cod.fin,
    )
    destinataire = replace(
        destinataire_original,
        surface=coi.surface,
        debut=offset_global + coi.debut,
        fin=offset_global + coi.fin,
    )
    proposition = replace(
        prop_cod,
        arguments=(agent, patient, destinataire),
        polarite="positive",
        texte_source=texte,
        debut_source=offset_global,
        fin_source=offset_global + len(phrase.rstrip(" .!?;:")),
        fragment_source=texte,
        voix="active",
        temps_grammatical="passe_compose",
        justification=prop_cod.justification + (
            "construction_double_clitique_COD_COI_passe_compose_reconnue",
            "accord_participe_COD_antepose_verifie_par_P40",
            "accord_sujet_auxiliaire_avoir_verifie_par_P40_et_P47",
            "absence_accord_participe_sur_COI_verifiee_par_P47",
            "identite_agent_commune_aux_deux_analyses",
            "trois_roles_agent_patient_destinataire_distincts",
            "preuves_patient_et_destinataire_separees",
            "phrase_originale_et_offsets_recalcules_conserves",
            "validation_humaine_requise",
        ),
    )
    return ResultatDoublePronomP48(
        "CANDIDAT_A_VALIDER",
        proposition,
        resolution_cod,
        resolution_coi,
        resolution_cod.antecedent,
        resolution_coi.antecedent,
        cod.surface,
        coi.surface,
        texte,
        (
            "double_clitique_passe_compose_resolu_par_P40_et_P47",
            "accord_COD_et_auxiliaire_verifies",
            "role_destinataire_non_relabelise_en_patient",
            "aucune_persistance_E1_ni_label_humain_cree",
        ),
    )
