# -*- coding: utf-8 -*-
"""D5-P52 — compilation prudente du lexique d'accord COD pluriel pour P50.

P52 n'invente aucune forme verbale. Chaque participe et chaque forme support
active est fourni explicitement. Le module compile une déclaration lexicale
unifiée en deux vues compatibles :
- P40 : accord du participe avec le COD antéposé (genre/nombre) ;
- P47 : résolution du COI et support verbal selon le nombre du sujet (a/ont).

Le contrat rejette les formes ou supports manquants et les collisions qui
rendraient la lecture ambiguë dans P40 ou P47.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from parseur_francais_prudent_d5_p22 import EntreeVerbeP22, normaliser_forme_verbale
from resolution_pronom_compose_p40 import EntreeParticipePasseP40
from pronoms_indirects_lui_leur_p45 import EntreeVerbeDativeP45
from passe_compose_pronom_indirect_p47 import EntreeParticipeDativeP47


class ErreurLexiqueAccordP52(ValueError):
    """Déclaration d'accord double clitique incohérente ou incomplète."""


@dataclass(frozen=True)
class EntreeAccordDoubleP52:
    """Une forme explicite de participe, plus ses deux supports lexicaux."""
    forme_participe: str
    lemme: str
    predicat: str
    genre_cod: str
    nombre_cod: str
    forme_support_cod_p35: str
    forme_support_datif_singulier: str
    forme_support_datif_pluriel: str

    def __post_init__(self):
        champs = (
            ("forme_participe", self.forme_participe),
            ("lemme", self.lemme),
            ("predicat", self.predicat),
            ("forme_support_cod_p35", self.forme_support_cod_p35),
            ("forme_support_datif_singulier", self.forme_support_datif_singulier),
            ("forme_support_datif_pluriel", self.forme_support_datif_pluriel),
        )
        for nom, valeur in champs:
            if not isinstance(valeur, str) or not valeur.strip():
                raise ErreurLexiqueAccordP52(nom + "_obligatoire")
        if self.genre_cod not in ("masculin", "feminin"):
            raise ErreurLexiqueAccordP52("genre_COD_masculin_ou_feminin_requis")
        if self.nombre_cod not in ("singulier", "pluriel"):
            raise ErreurLexiqueAccordP52("nombre_COD_singulier_ou_pluriel_requis")


@dataclass(frozen=True)
class LexiquesAccordDoubleP52:
    participes_cod_p40: tuple[EntreeParticipePasseP40, ...]
    participes_datifs_p47: tuple[EntreeParticipeDativeP47, ...]
    nombre_formes_cod: int
    nombre_formes_support_datifs: int
    raisons: tuple[str, ...]


def compiler_lexiques_accord_double_p52(
    declarations: Sequence[EntreeAccordDoubleP52],
    lexique_verbes_cod: Sequence[EntreeVerbeP22],
    lexique_verbes_datifs: Sequence[EntreeVerbeDativeP45],
) -> LexiquesAccordDoubleP52:
    """Compile des formes déclarées en lexiques P40 et P47, sans conjugaison."""
    if not isinstance(declarations, Sequence) or not declarations:
        raise ErreurLexiqueAccordP52("declarations_non_vides_requises")
    if not isinstance(lexique_verbes_cod, Sequence):
        raise ErreurLexiqueAccordP52("lexique_verbes_COD_sequence_requise")
    if not isinstance(lexique_verbes_datifs, Sequence):
        raise ErreurLexiqueAccordP52("lexique_verbes_datifs_sequence_requise")

    formes_vues: dict[str, EntreeAccordDoubleP52] = {}
    vues_p40: list[EntreeParticipePasseP40] = []
    vues_p47: list[EntreeParticipeDativeP47] = []

    for entree in declarations:
        if not isinstance(entree, EntreeAccordDoubleP52):
            raise ErreurLexiqueAccordP52("type_entree_accord_P52_invalide")
        cle_forme = normaliser_forme_verbale(entree.forme_participe)
        if cle_forme in formes_vues:
            raise ErreurLexiqueAccordP52(
                "forme_participe_non_unique_dans_lexique_P50:" + entree.forme_participe
            )
        formes_vues[cle_forme] = entree

        supports_cod = tuple(
            v for v in lexique_verbes_cod
            if isinstance(v, EntreeVerbeP22)
            and v.lemme == entree.lemme
            and v.predicat == entree.predicat
            and v.valence == "transitif_agent_patient"
            and v.temps_grammatical == "present"
            and any(
                normaliser_forme_verbale(f)
                == normaliser_forme_verbale(entree.forme_support_cod_p35)
                for f in v.formes
            )
        )
        if len(supports_cod) != 1:
            raise ErreurLexiqueAccordP52(
                "support_P35_absent_ou_ambigu:" + entree.forme_support_cod_p35
            )

        for nombre_sujet, support in (
            ("singulier", entree.forme_support_datif_singulier),
            ("pluriel", entree.forme_support_datif_pluriel),
        ):
            supports_datifs = tuple(
                v for v in lexique_verbes_datifs
                if isinstance(v, EntreeVerbeDativeP45)
                and v.lemme == entree.lemme
                and v.predicat == entree.predicat
                and v.temps_grammatical == "present"
                and v.accord_sujet_nombre == nombre_sujet
                and any(
                    normaliser_forme_verbale(f)
                    == normaliser_forme_verbale(support)
                    for f in v.formes
                )
            )
            if len(supports_datifs) != 1:
                raise ErreurLexiqueAccordP52(
                    "support_P45_absent_ou_ambigu:"
                    + support + ":" + nombre_sujet
                )

        vues_p40.append(EntreeParticipePasseP40(
            forme=entree.forme_participe,
            lemme=entree.lemme,
            predicat=entree.predicat,
            forme_support_p35=entree.forme_support_cod_p35,
            accord_genre=entree.genre_cod,
            accord_nombre=entree.nombre_cod,
        ))
        for nombre_sujet, support in (
            ("singulier", entree.forme_support_datif_singulier),
            ("pluriel", entree.forme_support_datif_pluriel),
        ):
            vues_p47.append(EntreeParticipeDativeP47(
                forme=entree.forme_participe,
                lemme=entree.lemme,
                predicat=entree.predicat,
                forme_support_p45=support,
                nombre_sujet=nombre_sujet,
            ))

    return LexiquesAccordDoubleP52(
        participes_cod_p40=tuple(vues_p40),
        participes_datifs_p47=tuple(vues_p47),
        nombre_formes_cod=len(vues_p40),
        nombre_formes_support_datifs=len(vues_p47),
        raisons=(
            "formes_de_participe_toutes_fournies_explicitement",
            "supports_P35_et_P45_verifies_dans_les_lexiques",
            "P40_recoit_genre_et_nombre_du_COD",
            "P47_recoit_le_support_verbal_du_nombre_du_sujet",
            "aucune_conjugaison_ni_forme_manquante_generee",
        ),
    )
