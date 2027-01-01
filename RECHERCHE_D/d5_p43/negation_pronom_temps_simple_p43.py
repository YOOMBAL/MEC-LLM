# -*- coding: utf-8 -*-
"""D5-P43 — négation explicite des clitiques COD aux temps simples.

Patron accepté : DET + sujet + ne/n + clitique COD + verbe lexicalisé
au présent, à l'imparfait ou au futur simple + pas/point.
P43 délègue l'antécédent et l'analyse à P35/P38, puis restaure la polarité.
"""
from __future__ import annotations

from dataclasses import replace
import re
from typing import Mapping, Sequence

from parseur_francais_prudent_d5_p22 import EntreeEntiteP22, EntreeVerbeP22, normaliser_forme_verbale, tokeniser
from resolution_pronom_objet_p35 import ContexteAnaphoriqueP35, ResultatResolutionP35
from resolution_pronom_elide_l_p38 import resoudre_pronom_objet_p38


def _refus(statut, texte, raisons, *, pronom=None, resultat_p22=None, antecedent=None, compatibles=()):
    return ResultatResolutionP35(statut, None, resultat_p22, pronom, antecedent,
                                 tuple(compatibles), texte, raisons)


def resoudre_pronom_objet_negatif_temps_simple_p43(
    texte: str,
    contexte: ContexteAnaphoriqueP35,
    lexique_entites: Mapping[str, EntreeEntiteP22 | Sequence[EntreeEntiteP22]],
    lexique_verbes: Sequence[EntreeVerbeP22],
) -> ResultatResolutionP35:
    """Résout « ne le/la/les/l' VERBE pas/point/jamais/plus » sans inventer de conjugaison."""
    if not isinstance(texte, str) or not texte.strip():
        return _refus("INDETERMINE", texte or "", ("phrase_vide",))
    if not isinstance(contexte, ContexteAnaphoriqueP35):
        raise ValueError("contexte_anaphorique_P35_requis")

    phrases = [x.strip() for x in re.split(r"(?<=[.!?])\s+", texte.strip()) if x.strip()]
    if len(phrases) != 1:
        return _refus("AMBIGU", texte, ("plusieurs_phrases_dans_un_seul_appel",))
    phrase = phrases[0]
    offset_global = texte.find(phrase)
    jetons = tokeniser(phrase)
    if len(jetons) < 6:
        return _refus("INDETERMINE", texte, ("structure_negative_temps_simple_insuffisante",))

    ne_token, clitique, verbe_token, marqueur_pas = jetons[-4:]
    if ne_token.normalise not in {"ne", "n"}:
        return _refus("INDETERMINE", texte, ("marqueur_ne_ou_n_avant_clitique_requis",))
    if marqueur_pas.normalise not in {"pas", "point", "jamais", "plus"}:
        return _refus("INDETERMINE", texte, ("marqueur_pas_ou_point_final_requis",))
    if clitique.normalise not in {"le", "la", "les", "l"}:
        return _refus("INDETERMINE", texte, ("clitique_COD_le_la_les_l_attendu",))

    if not phrase[ne_token.fin:clitique.debut].isspace():
        return _refus("INDETERMINE", texte, ("espace_ne_clitique_invalide",), pronom=clitique.surface)
    segment_clitique = phrase[clitique.debut:verbe_token.debut]
    est_elide = clitique.normalise == "l"
    if est_elide:
        if segment_clitique.casefold() not in {"l'", "l’"}:
            return _refus("INDETERMINE", texte, ("apostrophe_elision_absente_ou_espace_interdit",), pronom=clitique.surface)
    elif (
        segment_clitique[:len(clitique.surface)].casefold() != clitique.surface.casefold()
        or not segment_clitique[len(clitique.surface):].isspace()
    ):
        return _refus("INDETERMINE", texte, ("separation_clitique_verbe_invalide",), pronom=clitique.surface)
    if not phrase[verbe_token.fin:marqueur_pas.debut].isspace():
        return _refus("INDETERMINE", texte, ("espace_verbe_marqueur_final_invalide",), pronom=clitique.surface)

    marqueurs = {"ne", "n", "pas", "point", "jamais", "plus"}
    if any(t.normalise in marqueurs for t in jetons[:-4]):
        return _refus("INDETERMINE", texte, ("negation_multiple_ou_mal_placee",), pronom=clitique.surface)

    formes = tuple(
        entree for entree in lexique_verbes
        if isinstance(entree, EntreeVerbeP22)
        and entree.valence == "transitif_agent_patient"
        and entree.temps_grammatical in ("present", "imparfait", "futur_simple")
        and any(normaliser_forme_verbale(forme) == normaliser_forme_verbale(verbe_token.surface)
                for forme in entree.formes)
    )
    if not formes:
        return _refus("INDETERMINE", texte, ("forme_verbale_absente_du_lexique_temps_simple_P22",), pronom=clitique.surface)
    signatures = {(e.lemme, e.predicat, e.valence, e.temps_grammatical, e.accord_sujet_nombre) for e in formes}
    if len(signatures) != 1:
        return _refus("AMBIGU", texte, ("forme_verbale_associee_a_plusieurs_lectures_P22",), pronom=clitique.surface)

    # Retirer uniquement ne/n et le marqueur négatif final pour réutiliser P35/P38.
    synthetique = phrase[:ne_token.debut] + phrase[clitique.debut:verbe_token.fin] + phrase[marqueur_pas.fin:]
    resolution = resoudre_pronom_objet_p38(synthetique, contexte, lexique_entites, lexique_verbes)
    if resolution.statut != "CANDIDAT_A_VALIDER" or resolution.proposition is None:
        return replace(
            resolution, texte_original=texte, pronom=clitique.surface,
            raisons=resolution.raisons + ("negation_P43_reconnue_mais_resolution_P35_P38_non_validee",),
        )

    proposition = resolution.proposition
    agents = tuple(a for a in proposition.arguments if a.role == "agent")
    patients = tuple(a for a in proposition.arguments if a.role == "patient")
    if len(agents) != 1 or len(patients) != 1:
        return _refus("INDETERMINE", texte, ("roles_agent_patient_non_uniques_apres_P35_P38",),
                      resultat_p22=resolution.resultat_p22, pronom=clitique.surface,
                      antecedent=resolution.antecedent, compatibles=resolution.mentions_compatibles)

    fin_clitique = verbe_token.debut if est_elide else clitique.fin
    patient = replace(patients[0], surface=phrase[clitique.debut:fin_clitique],
                      debut=offset_global + clitique.debut, fin=offset_global + fin_clitique)
    proposition = replace(
        proposition, arguments=(agents[0], patient), polarite="negative",
        texte_source=texte, debut_source=offset_global,
        fin_source=offset_global + len(phrase.rstrip(" .!?;:")), fragment_source=texte,
        justification=proposition.justification + (
            "negation_ne_ou_n_pas_ou_point_explicitement_reconnue",
            "polarite_negative_restituee_depuis_la_phrase_originale",
            "temps_simple_fourni_explicitement_par_lexique_P22",
            "phrase_source_et_offsets_originaux_conserves",
        ),
    )
    return ResultatResolutionP35(
        "CANDIDAT_A_VALIDER", proposition, resolution.resultat_p22, clitique.surface,
        resolution.antecedent, resolution.mentions_compatibles, texte,
        ("clitique_COD_negatif_resolu_par_antecedent_unique", "polarite_negative_conservee",
         "temps_simple_reconnu_sans_conjugaison_inventee",
         "aucune_persistance_E1_ni_label_humain_cree"),
    )
