# -*- coding: utf-8 -*-
"""D5-P53 — double clitique négatif composé avec COD pluriel.

P53 assemble le compilateur lexical P52 et le résolveur P51. Il exige au moins
une forme de participe COD explicitement déclarée au pluriel, compile les vues
P40/P47 à partir des supports P35/P45 fournis, puis délègue le texte négatif à
P51. Aucune forme n'est générée ou régularisée.
"""
from __future__ import annotations

from typing import Mapping, Sequence

from parseur_francais_prudent_d5_p22 import EntreeEntiteP22, EntreeVerbeP22
from pronoms_indirects_lui_leur_p45 import EntreeVerbeDativeP45
from resolution_pronom_objet_p35 import ContexteAnaphoriqueP35
from double_clitique_cod_coi_p48 import ResultatDoublePronomP48
from accords_cod_pluriel_double_clitique_p52 import (
    EntreeAccordDoubleP52,
    ErreurLexiqueAccordP52,
    compiler_lexiques_accord_double_p52,
)
from negation_double_clitique_passe_compose_p51 import (
    resoudre_double_clitique_negatif_passe_compose_p51,
)


class ErreurNegationCODPlurielP53(ValueError):
    """Déclaration lexicale non conforme au périmètre P53."""


def resoudre_negation_double_clitique_cod_pluriel_passe_compose_p53(
    texte: str,
    contexte_patient: ContexteAnaphoriqueP35,
    contexte_destinataire: ContexteAnaphoriqueP35,
    lexique_entites: Mapping[str, EntreeEntiteP22 | Sequence[EntreeEntiteP22]],
    lexique_verbes_cod: Sequence[EntreeVerbeP22],
    lexique_verbes_datifs: Sequence[EntreeVerbeDativeP45],
    declarations_participes: Sequence[EntreeAccordDoubleP52],
) -> ResultatDoublePronomP48:
    """Résout « ne les lui/leur a/ont ... participe pluriel » via P51/P52.

    Les déclarations doivent fournir explicitement le participe accordé avec
    les COD pluriels (masculin et/ou féminin), ainsi que les supports présents
    P35 et P45 pour les sujets singuliers et pluriels.
    """
    if not isinstance(contexte_patient, ContexteAnaphoriqueP35):
        raise ErreurNegationCODPlurielP53("contexte_patient_P35_requis")
    if not isinstance(contexte_destinataire, ContexteAnaphoriqueP35):
        raise ErreurNegationCODPlurielP53("contexte_destinataire_P35_requis")

    declarations = tuple(declarations_participes)
    if not any(
        isinstance(e, EntreeAccordDoubleP52) and e.nombre_cod == "pluriel"
        for e in declarations
    ):
        raise ErreurNegationCODPlurielP53(
            "au_moins_une_forme_participe_COD_pluriel_explicite_requise"
        )
    try:
        lexiques = compiler_lexiques_accord_double_p52(
            declarations, lexique_verbes_cod, lexique_verbes_datifs
        )
    except ErreurLexiqueAccordP52:
        raise

    return resoudre_double_clitique_negatif_passe_compose_p51(
        texte,
        contexte_patient,
        contexte_destinataire,
        lexique_entites,
        lexique_verbes_cod,
        lexiques.participes_cod_p40,
        lexique_verbes_datifs,
        lexiques.participes_datifs_p47,
    )
