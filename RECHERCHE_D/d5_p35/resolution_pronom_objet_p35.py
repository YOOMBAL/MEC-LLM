# -*- coding: utf-8 -*-
"""D5-P35 — résolution conservatrice des pronoms objets le/la/les.

P35 ne devine pas les antécédents. Il exige des mentions antérieures
explicitement sourcées, vérifie leurs offsets et traits morphologiques, puis
résout seulement si une identité unique demeure compatible avec le pronom.
La phrase est ensuite contrôlée par P22; le texte et les offsets de sortie
sont remappés sur la phrase originale, pas sur l'expansion technique.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
import re
from typing import Mapping, Sequence

from parseur_francais_prudent_d5_p22 import (
    ArgumentP22,
    EntreeEntiteP22,
    EntreeVerbeP22,
    PropositionP22,
    ResultatParseP22,
    analyser_phrase_francaise,
    normaliser_forme_verbale,
    tokeniser,
)


class ErreurResolutionP35(ValueError):
    """Contexte anaphorique mal formé ou incohérent."""


@dataclass(frozen=True)
class MentionAntecedentP35:
    identifiant_entite: str
    type_entite: str
    genre: str | None
    nombre: str | None
    surface: str
    debut: int
    fin: int
    preuve_id: str
    localisateur: str

    def __post_init__(self):
        if not self.identifiant_entite.strip() or not self.type_entite.strip():
            raise ErreurResolutionP35("identite_ou_type_antecedent_absent")
        if not self.surface.strip() or not self.preuve_id.strip() or not self.localisateur.strip():
            raise ErreurResolutionP35("surface_ou_provenance_antecedent_absente")
        if type(self.debut) is not int or type(self.fin) is not int:
            raise ErreurResolutionP35("offset_antecedent_invalide")
        if self.debut < 0 or self.fin <= self.debut:
            raise ErreurResolutionP35("intervalle_antecedent_invalide")
        if self.genre not in (None, "masculin", "feminin"):
            raise ErreurResolutionP35("genre_antecedent_invalide")
        if self.nombre not in (None, "singulier", "pluriel"):
            raise ErreurResolutionP35("nombre_antecedent_invalide")


@dataclass(frozen=True)
class ContexteAnaphoriqueP35:
    texte_precedent: str
    mentions: tuple[MentionAntecedentP35, ...]

    def __post_init__(self):
        if not self.texte_precedent.strip():
            raise ErreurResolutionP35("contexte_precedent_vide")
        if not isinstance(self.mentions, tuple):
            raise ErreurResolutionP35("mentions_doivent_etre_un_tuple")


@dataclass(frozen=True)
class ResultatResolutionP35:
    statut: str
    proposition: PropositionP22 | None
    resultat_p22: ResultatParseP22 | None
    pronom: str | None
    antecedent: MentionAntecedentP35 | None
    mentions_compatibles: tuple[MentionAntecedentP35, ...]
    texte_original: str
    raisons: tuple[str, ...]


_PRONOMS = {
    "le": ("masculin", "singulier"),
    "la": ("feminin", "singulier"),
    "les": (None, "pluriel"),
}
_NEGATION = {"ne", "n", "pas", "point"}


def _verifier_mentions(context: ContexteAnaphoriqueP35) -> None:
    par_id = {}
    for mention in context.mentions:
        if not isinstance(mention, MentionAntecedentP35):
            raise ErreurResolutionP35("type_mention_antecedent_invalide")
        if mention.fin > len(context.texte_precedent):
            raise ErreurResolutionP35("offset_antecedent_hors_contexte")
        observe = context.texte_precedent[mention.debut:mention.fin]
        if observe != mention.surface:
            raise ErreurResolutionP35(
                "surface_antecedent_ne_correspond_pas_aux_offsets:"
                + mention.identifiant_entite
            )
        traits = (
            mention.type_entite, mention.genre, mention.nombre
        )
        ancien = par_id.get(mention.identifiant_entite)
        if ancien is not None and ancien != traits:
            raise ErreurResolutionP35(
                "identite_antecedent_associee_a_des_traits_contradictoires:"
                + mention.identifiant_entite
            )
        par_id[mention.identifiant_entite] = traits


def _compatible(pronom: str, mention: MentionAntecedentP35) -> bool:
    genre_attendu, nombre_attendu = _PRONOMS[pronom]
    if mention.nombre is None:
        return False
    if mention.nombre != nombre_attendu:
        return False
    if genre_attendu is not None:
        return mention.genre == genre_attendu
    return True


def _lexique_contient_antecedent(
    surface: str,
    mention: MentionAntecedentP35,
    lexique_entites: Mapping[str, EntreeEntiteP22 | Sequence[EntreeEntiteP22]],
) -> bool:
    valeurs = lexique_entites.get(surface)
    if valeurs is None:
        return False
    if isinstance(valeurs, EntreeEntiteP22):
        valeurs = (valeurs,)
    else:
        valeurs = tuple(valeurs)
    return any(
        x.identifiant == mention.identifiant_entite
        and x.type_entite == mention.type_entite
        for x in valeurs
    )


def resoudre_pronom_objet_p35(
    texte: str,
    contexte: ContexteAnaphoriqueP35,
    lexique_entites: Mapping[
        str, EntreeEntiteP22 | Sequence[EntreeEntiteP22]
    ],
    lexique_verbes: Sequence[EntreeVerbeP22],
) -> ResultatResolutionP35:
    """Analyse une forme simple « DET sujet le/la/les VERBE ».

    Formes prises en charge :
    - présent : « Le capteur la mesure. »
    - imparfait : « Le capteur la mesurait. »
    - futur simple : « Le capteur la mesurera. »

    Le pronom est seulement résolu si les mentions antérieures sourcées
    contiennent une identité unique compatible en genre/nombre et enregistrée
    dans le lexique contrôlé. Les temps composés, la négation, les pronoms
    indirects, les propositions multiples et les clitiques complexes sont
    volontairement hors périmètre.
    """
    if not isinstance(contexte, ContexteAnaphoriqueP35):
        raise ErreurResolutionP35("contexte_anaphorique_P35_requis")
    _verifier_mentions(contexte)

    if not isinstance(texte, str) or not texte.strip():
        return ResultatResolutionP35(
            "INDETERMINE", None, None, None, None, (), texte or "",
            ("phrase_vide",),
        )
    phrases = [
        x.strip() for x in re.split(r"(?<=[.!?])\s+", texte.strip()) if x.strip()
    ]
    if len(phrases) != 1:
        return ResultatResolutionP35(
            "AMBIGU", None, None, None, None, (), texte,
            ("plusieurs_phrases_dans_un_seul_appel",),
        )
    phrase = phrases[0]
    offset_global = texte.find(phrase)
    jetons = tokeniser(phrase)
    if len(jetons) < 4:
        return ResultatResolutionP35(
            "INDETERMINE", None, None, None, None, (), texte,
            ("structure_trop_courte_pour_pronom_objet",),
        )
    if any(t.normalise in _NEGATION for t in jetons):
        return ResultatResolutionP35(
            "INDETERMINE", None, None, None, None, (), texte,
            ("negation_clitique_non_prise_en_charge_par_P35",),
        )
    if jetons[0].normalise not in {"le", "la", "les", "un", "une", "des"}:
        return ResultatResolutionP35(
            "INDETERMINE", None, None, None, None, (), texte,
            ("determinant_sujet_non_reconnu",),
        )

    formes = {}
    for entree in lexique_verbes:
        if entree.valence != "transitif_agent_patient":
            continue
        if entree.temps_grammatical not in ("present", "imparfait", "futur_simple"):
            continue
        for forme in entree.formes:
            formes.setdefault(normaliser_forme_verbale(forme), []).append(entree)
    indices = [
        i for i, t in enumerate(jetons)
        if normaliser_forme_verbale(t.surface) in formes
    ]
    if len(indices) != 1:
        statut = "AMBIGU" if len(indices) > 1 else "INDETERMINE"
        return ResultatResolutionP35(
            statut, None, None, None, None, (), texte,
            ("plusieurs_verbes_reconnus" if len(indices) > 1 else "verbe_non_reconnu",),
        )
    iv = indices[0]
    if iv != len(jetons) - 1:
        return ResultatResolutionP35(
            "INDETERMINE", None, None, None, None, (), texte,
            ("forme_clitique_P35_exige_un_verbe_final",),
        )
    if iv < 3:
        return ResultatResolutionP35(
            "INDETERMINE", None, None, None, None, (), texte,
            ("groupe_sujet_insuffisant",),
        )
    pronom_token = jetons[iv - 1]
    pronom = pronom_token.normalise
    if pronom not in _PRONOMS:
        return ResultatResolutionP35(
            "INDETERMINE", None, None, None, None, (), texte,
            ("pronom_objet_le_la_les_attendu",),
        )

    compatibles = tuple(
        m for m in contexte.mentions if _compatible(pronom, m)
    )
    par_entite = {}
    for mention in compatibles:
        par_entite.setdefault(mention.identifiant_entite, mention)
    compatibles_uniques = tuple(par_entite.values())
    if not compatibles_uniques:
        return ResultatResolutionP35(
            "INDETERMINE", None, None, pronom, None, (),
            texte,
            ("aucun_antecedent_sourcé_compatible_en_genre_nombre",),
        )
    if len(compatibles_uniques) > 1:
        return ResultatResolutionP35(
            "AMBIGU", None, None, pronom, None, compatibles_uniques,
            texte,
            ("plusieurs_antecedents_compatibles_refus_de_choisir_arbitrairement",),
        )

    antecedent = compatibles_uniques[0]
    if not _lexique_contient_antecedent(
        antecedent.surface, antecedent, lexique_entites
    ):
        return ResultatResolutionP35(
            "INDETERMINE", None, None, pronom, antecedent, (),
            texte,
            ("identite_antecedent_absente_ou_differente_du_lexique_controle",),
        )
    cle_pronom = pronom
    if cle_pronom in lexique_entites:
        return ResultatResolutionP35(
            "AMBIGU", None, None, pronom, None, compatibles_uniques,
            texte,
            ("collision_pronom_entree_lexicale_existante",),
        )

    # Expansion technique uniquement pour réutiliser la grammaire P22 :
    # la phrase source et ses offsets seront reconstruits sur l'original.
    prefixe = phrase[:pronom_token.debut]
    verbe = phrase[jetons[iv].debut:jetons[iv].fin]
    suffixe = phrase[jetons[iv].fin:]
    expansion = prefixe + verbe + " " + pronom_token.surface + " " + antecedent.surface + suffixe

    lexique_etendu = dict(lexique_entites)
    lexique_etendu[cle_pronom] = EntreeEntiteP22(
        antecedent.identifiant_entite,
        antecedent.type_entite,
        antecedent.genre,
        antecedent.nombre,
    )
    resultat_p22 = analyser_phrase_francaise(
        expansion,
        lexique_entites=lexique_etendu,
        lexique_verbes=lexique_verbes,
    )
    if resultat_p22.statut != "CANDIDAT_A_VALIDER" or resultat_p22.proposition is None:
        return ResultatResolutionP35(
            resultat_p22.statut, None, resultat_p22, pronom,
            antecedent, compatibles_uniques, texte,
            resultat_p22.raisons + ("expansion_anaphorique_non_resolue_par_P22",),
        )

    proposition = resultat_p22.proposition
    subject_tokens = jetons[1:iv-1]
    if not subject_tokens:
        return ResultatResolutionP35(
            "INDETERMINE", None, resultat_p22, pronom,
            antecedent, compatibles_uniques, texte,
            ("sujet_absent_apres_determinant",),
        )
    agent = replace(
        proposition.arguments[0],
        surface=" ".join(t.surface for t in subject_tokens),
        debut=offset_global + subject_tokens[0].debut,
        fin=offset_global + subject_tokens[-1].fin,
    )
    patient = replace(
        proposition.arguments[1],
        surface=pronom_token.surface,
        debut=offset_global + pronom_token.debut,
        fin=offset_global + pronom_token.fin,
    )
    proposition = replace(
        proposition,
        arguments=(agent, patient),
        texte_source=phrase,
        debut_source=offset_global,
        fin_source=offset_global + len(phrase.rstrip(" .!?;:")),
        fragment_source=phrase,
        justification=proposition.justification + (
            "pronom_objet_resolu_par_antecedent_unique",
            "antecedent_source:" + antecedent.localisateur,
            "antecedent_preuve:" + antecedent.preuve_id,
            "expansion_technique_non_substituée_au_texte_source",
            "validation_humaine_requise",
        ),
    )
    return ResultatResolutionP35(
        "CANDIDAT_A_VALIDER",
        proposition,
        resultat_p22,
        pronom,
        antecedent,
        compatibles_uniques,
        texte,
        (
            "pronom_objet_le_la_les_resolu_par_une_identite_unique",
            "genre_nombre_verifies_sur_mention_precedente",
            "mention_antecedente_exactement_localisee",
            "texte_source_et_offsets_originaux_conserves",
            "aucune_persistance_E1_ni_label_humain_cree",
        ),
    )
