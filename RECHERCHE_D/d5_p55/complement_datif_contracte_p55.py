# -*- coding: utf-8 -*-
"""D5-P55 — contractions nominales du complément dative « au / aux ».

P55 étend le patron P54 aux contractions usuelles :
- « au » -> préposition « à » + déterminant « le » ;
- « aux » -> préposition « à » + déterminant « les ».

La normalisation est uniquement technique. P55 délègue les trois groupes,
le verbe et l'accord à P54, puis restaure exactement le groupe nominal
contracté, la phrase originale et les offsets source. La sortie garde le type
P54 pour réutiliser son pont P17 ternaire sans fabriquer de pronom.
"""
from __future__ import annotations

from dataclasses import replace
import re
from typing import Mapping, Sequence

from parseur_francais_prudent_d5_p22 import (
    EntreeEntiteP22,
    EntreeVerbeP22,
    tokeniser,
)
from pronoms_indirects_lui_leur_p45 import EntreeVerbeDativeP45
from resolution_pronom_objet_p35 import ContexteAnaphoriqueP35
from complement_datif_nominal_p54 import (
    ResultatDativeExpliciteP54,
    est_construction_dative_explicite_p54,
    resoudre_complement_datif_nominal_p54,
)


class ErreurDativeContracteeP55(ValueError):
    """Contrat de contraction nominale P55 invalide."""


def _phrases(texte: str) -> tuple[str, ...]:
    return tuple(
        x.strip()
        for x in re.split(r"(?<=[.!?])\s+", texte.strip())
        if x.strip()
    )


def _developper_contraction(phrase: str):
    jetons = tokeniser(phrase)
    contractions = tuple(
        t for t in jetons if t.surface.casefold() in {"au", "aux"}
    )
    if len(contractions) != 1:
        return None
    token = contractions[0]
    remplacement = "à le" if token.surface.casefold() == "au" else "à les"
    synthetique = (
        phrase[:token.debut] + remplacement + phrase[token.fin:]
    )
    delta = len(remplacement) - (token.fin - token.debut)
    return synthetique, token, delta


def est_construction_dative_contractee_p55(
    texte: str,
    lexique_verbes_cod: Sequence[EntreeVerbeP22],
    lexique_verbes_datifs: Sequence[EntreeVerbeDativeP45],
) -> bool:
    """Détecte une unique contraction au/aux qui devient une construction P54."""
    if not isinstance(texte, str) or not texte.strip():
        return False
    try:
        phrases = _phrases(texte)
        if len(phrases) != 1:
            return False
        phrase = phrases[0]
        construit = _developper_contraction(phrase)
        if construit is None:
            return False
        synthetique, _, _ = construit
        if any(t.surface.casefold() == "à" for t in tokeniser(phrase)):
            return False
        return est_construction_dative_explicite_p54(
            synthetique, lexique_verbes_cod, lexique_verbes_datifs
        )
    except (TypeError, ValueError):
        return False


def resoudre_complement_datif_contracte_p55(
    texte: str,
    lexique_entites: Mapping[
        str, EntreeEntiteP22 | Sequence[EntreeEntiteP22]
    ],
    lexique_verbes_cod: Sequence[EntreeVerbeP22],
    lexique_verbes_datifs: Sequence[EntreeVerbeDativeP45],
) -> ResultatDativeExpliciteP54:
    """Résout « sujet + verbe + COD + au/aux + GN » via P54."""
    if not isinstance(texte, str) or not texte.strip():
        return ResultatDativeExpliciteP54(
            "INDETERMINE", None, texte or "", ("phrase_vide",)
        )
    phrases = _phrases(texte)
    if len(phrases) != 1:
        return ResultatDativeExpliciteP54(
            "AMBIGU", None, texte, ("plusieurs_phrases_dans_un_seul_appel",)
        )
    phrase = phrases[0]
    offset_global = texte.find(phrase)
    construit = _developper_contraction(phrase)
    if construit is None:
        return ResultatDativeExpliciteP54(
            "INDETERMINE", None, texte, ("une_unique_contraction_au_ou_aux_requise",)
        )
    synthetique_phrase, token_contraction, delta = construit
    if any(t.surface.casefold() == "à" for t in tokeniser(phrase)):
        return ResultatDativeExpliciteP54(
            "INDETERMINE", None, texte,
            ("contraction_au_aux_et_preposition_a_supplementaire_hors_perimetre",),
        )

    # Réinjecter les espaces de bord pour que les offsets de P54 restent
    # référencés sur le texte original, puis corriger uniquement le groupe
    # destinataire dont le début suit la contraction.
    synthetique = (
        texte[:offset_global]
        + synthetique_phrase
        + texte[offset_global + len(phrase):]
    )
    resolution = resoudre_complement_datif_nominal_p54(
        synthetique, lexique_entites, lexique_verbes_cod, lexique_verbes_datifs
    )
    if resolution.statut != "CANDIDAT_A_VALIDER" or resolution.proposition is None:
        return replace(
            resolution,
            texte_original=texte,
            raisons=resolution.raisons + (
                "contraction_P55_reconnue_mais_resolution_P54_non_validee",
            ),
        )

    proposition = resolution.proposition
    if len(proposition.arguments) != 3:
        return ResultatDativeExpliciteP54(
            "INDETERMINE", None, texte,
            ("trois_roles_attendus_apres_P54",),
        )
    agent, patient, destinataire = proposition.arguments
    debut_contraction_original = offset_global + token_contraction.debut
    fin_destinataire_original = destinataire.fin - delta
    surface_destinataire_original = texte[
        debut_contraction_original:fin_destinataire_original
    ]
    destinataire = replace(
        destinataire,
        surface=surface_destinataire_original,
        debut=debut_contraction_original,
        fin=fin_destinataire_original,
    )
    proposition = replace(
        proposition,
        arguments=(agent, patient, destinataire),
        texte_source=texte,
        debut_source=offset_global,
        fin_source=offset_global + len(phrase.rstrip(" .!?;:")),
        fragment_source=texte,
        justification=proposition.justification + (
            "contraction_au_ou_aux_reconnue_par_P55",
            "developpement_technique_vers_a_le_ou_a_les",
            "surface_destinataire_originale_au_ou_aux_restauree",
            "offsets_destinataire_recalcules_sur_texte_original",
            "phrase_originale_et_SHA256_reconstruits_par_le_pont_P17",
            "validation_humaine_requise",
        ),
    )
    return replace(
        resolution,
        proposition=proposition,
        texte_original=texte,
        raisons=resolution.raisons + (
            "complement_datif_contracte_resolu_par_P54_P55",
            "role_destinataire_conserve",
            "aucune_persistance_E1_ni_label_humain_cree",
        ),
    )
