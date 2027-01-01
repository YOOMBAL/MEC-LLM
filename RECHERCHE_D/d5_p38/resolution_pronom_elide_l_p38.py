# -*- coding: utf-8 -*-
"""D5-P38 — résolution prudente du clitique élidé « l' ».

Le clitique élidé ne porte pas le genre : contrairement à « le » et « la »,
il ne permet pas de filtrer les antécédents par genre. P38 exige donc une
identité singulière unique dans le contexte sourcé avant de déléguer la
micro-analyse à P35. Le texte et les offsets de sortie restent ceux d'origine.
"""
from __future__ import annotations

from dataclasses import replace
import re
from typing import Mapping, Sequence

from parseur_francais_prudent_d5_p22 import EntreeEntiteP22, EntreeVerbeP22
from resolution_pronom_objet_p35 import (
    ContexteAnaphoriqueP35,
    MentionAntecedentP35,
    ResultatResolutionP35,
    resoudre_pronom_objet_p35,
)


class ErreurResolutionP38(ValueError):
    """Contexte élidé mal formé ou incohérent."""


_ELISION = re.compile(r"(?<![\w])[lL][’'](?=[A-Za-zÀ-ÖØ-öø-ÿ])", re.UNICODE)


def _refus(
    statut: str,
    texte: str,
    raisons: tuple[str, ...],
    compatibles: tuple[MentionAntecedentP35, ...] = (),
) -> ResultatResolutionP35:
    return ResultatResolutionP35(
        statut, None, None, "l'", None, compatibles, texte, raisons
    )


def _verifier_contexte(context: ContexteAnaphoriqueP35) -> None:
    if not isinstance(context, ContexteAnaphoriqueP35):
        raise ErreurResolutionP38("contexte_anaphorique_P35_requis")
    traits_par_id = {}
    for mention in context.mentions:
        if not isinstance(mention, MentionAntecedentP35):
            raise ErreurResolutionP38("type_mention_antecedent_invalide")
        if mention.fin > len(context.texte_precedent):
            raise ErreurResolutionP38("offset_antecedent_hors_contexte")
        if context.texte_precedent[mention.debut:mention.fin] != mention.surface:
            raise ErreurResolutionP38(
                "surface_antecedent_ne_correspond_pas_aux_offsets:"
                + mention.identifiant_entite
            )
        traits = (mention.type_entite, mention.genre, mention.nombre)
        ancien = traits_par_id.get(mention.identifiant_entite)
        if ancien is not None and ancien != traits:
            raise ErreurResolutionP38(
                "identite_antecedent_associee_a_des_traits_contradictoires:"
                + mention.identifiant_entite
            )
        traits_par_id[mention.identifiant_entite] = traits


def resoudre_pronom_elide_l_p38(
    texte: str,
    contexte: ContexteAnaphoriqueP35,
    lexique_entites: Mapping[
        str, EntreeEntiteP22 | Sequence[EntreeEntiteP22]
    ],
    lexique_verbes: Sequence[EntreeVerbeP22],
) -> ResultatResolutionP35:
    """Résout uniquement « l' + verbe » au présent/imparfait/futur simple.

    « l' » est singulier, mais ne révèle ni masculin ni féminin. Toute identité
    singulière concurrente, ou tout antécédent dont le nombre est inconnu,
    empêche une résolution. La forme transformée est une expansion technique
    de longueur contrôlée ; elle n'est jamais rendue comme preuve source.
    """
    if not isinstance(texte, str) or not texte.strip():
        return _refus("INDETERMINE", texte or "", ("phrase_vide",))
    _verifier_contexte(contexte)

    elisions = tuple(_ELISION.finditer(texte))
    if not elisions:
        return _refus(
            "INDETERMINE", texte,
            ("clitique_elide_l_apostrophe_non_detecte",),
        )
    if len(elisions) > 1:
        return _refus(
            "AMBIGU", texte,
            ("plusieurs_clitiques_elides_dans_la_meme_phrase",),
        )
    elision = elisions[0]

    par_identite = {}
    nombres_inconnus = []
    for mention in contexte.mentions:
        if mention.nombre == "singulier":
            par_identite.setdefault(mention.identifiant_entite, mention)
        elif mention.nombre is None:
            nombres_inconnus.append(mention)

    candidats = tuple(par_identite.values())
    if len(candidats) > 1:
        return _refus(
            "AMBIGU", texte,
            ("plusieurs_antecedents_singuliers_possibles_pour_l_elision",),
            candidats,
        )
    if nombres_inconnus:
        return _refus(
            "INDETERMINE", texte,
            ("nombre_inconnu_sur_un_antecedent_potentiellement_compatible",),
            candidats,
        )
    if not candidats:
        return _refus(
            "INDETERMINE", texte,
            ("aucun_antecedent_singulier_sourcé",),
        )

    antecedent = candidats[0]
    if antecedent.genre not in ("masculin", "feminin"):
        return _refus(
            "INDETERMINE", texte,
            ("genre_antecedent_inconnu_pour_expansion_grammaticale",),
            candidats,
        )

    # P35 attend un token explicite le/la immédiatement avant le verbe.
    # « l' » est remplacé par le même nombre de caractères, suivi d'un espace ;
    # tous les offsets situés avant l'élision restent inchangés.
    clitique = "la " if antecedent.genre == "feminin" else "le "
    texte_etendu = texte[:elision.start()] + clitique + texte[elision.end():]
    contexte_unique = ContexteAnaphoriqueP35(
        contexte.texte_precedent,
        tuple(
            m for m in contexte.mentions
            if m.identifiant_entite == antecedent.identifiant_entite
        ),
    )
    resultat = resoudre_pronom_objet_p35(
        texte_etendu, contexte_unique, lexique_entites, lexique_verbes
    )
    if resultat.statut != "CANDIDAT_A_VALIDER" or resultat.proposition is None:
        return replace(
            resultat,
            pronom="l'",
            texte_original=texte,
            raisons=resultat.raisons + (
                "expansion_elidee_P38_non_resolue_par_P35",
            ),
        )

    proposition = resultat.proposition
    if len(proposition.arguments) != 2:
        return _refus(
            "INDETERMINE", texte,
            ("nombre_arguments_inattendu_apres_P35",), candidats,
        )
    patients = [a for a in proposition.arguments if a.role == "patient"]
    if len(patients) != 1:
        return _refus(
            "INDETERMINE", texte,
            ("role_patient_unique_absent_apres_P35",), candidats,
        )
    patient = replace(
        patients[0],
        surface=texte[elision.start():elision.end()],
        debut=elision.start(),
        fin=elision.end(),
    )
    arguments = tuple(
        patient if argument.role == "patient" else argument
        for argument in proposition.arguments
    )
    phrases = [
        x.strip()
        for x in re.split(r"(?<=[.!?])\s+", texte.strip())
        if x.strip()
    ]
    if len(phrases) != 1:
        return _refus(
            "AMBIGU", texte,
            ("plusieurs_phrases_dans_un_seul_appel",), candidats,
        )
    phrase = phrases[0]
    offset = texte.find(phrase)
    fin_source = offset + len(phrase.rstrip(" .!?;:"))
    proposition = replace(
        proposition,
        arguments=arguments,
        texte_source=texte,
        debut_source=offset,
        fin_source=fin_source,
        fragment_source=texte,
        justification=proposition.justification + (
            "pronom_elide_l_resolu_par_une_identite_singuliere_unique",
            "genre_utilise_uniquement_pour_expansion_grammaticale",
            "offsets_patient_remappes_sur_elision_originale",
            "texte_source_original_conserve",
        ),
    )
    return replace(
        resultat,
        proposition=proposition,
        pronom=texte[elision.start():elision.end()],
        texte_original=texte,
        antecedent=antecedent,
        mentions_compatibles=candidats,
        raisons=resultat.raisons + (
            "clitique_elide_l_resolu_apres_controle_de_unicite_singuliere",
            "aucune_resolution_par_proximite_ou_par_genre_seul",
        ),
    )


def resoudre_pronom_objet_p38(
    texte: str,
    contexte: ContexteAnaphoriqueP35,
    lexique_entites: Mapping[
        str, EntreeEntiteP22 | Sequence[EntreeEntiteP22]
    ],
    lexique_verbes: Sequence[EntreeVerbeP22],
) -> ResultatResolutionP35:
    """Route « l' / l’ » vers P38 et le/la/les vers le résolveur P35.

    Le résultat conserve le contrat P35, ce qui permet aux ponts P36/P37 de
    consommer les deux familles de clitiques sans modifier leur provenance.
    """
    if isinstance(texte, str) and _ELISION.search(texte):
        return resoudre_pronom_elide_l_p38(
            texte, contexte, lexique_entites, lexique_verbes
        )
    return resoudre_pronom_objet_p35(
        texte, contexte, lexique_entites, lexique_verbes
    )
