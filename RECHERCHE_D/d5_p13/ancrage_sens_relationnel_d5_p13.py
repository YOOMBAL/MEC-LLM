# -*- coding: utf-8 -*-
"""D5-P13 — ancrage par identité de sens relationnel.

P13 peut proposer une relation cible même si le recouvrement lexical est faible,
mais seulement lorsque les deux prédicats pointent vers le même identifiant de
sens documenté. Ces identifiants sont déclarés; ils ne sont pas appris ici.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Sequence

_ROOT = Path(__file__).resolve().parents[1]
for _dossier in ("d5_p02", "d5_p03", "d5_p06", "d5_p07", "d5_p09", "d5_p10", "d5_p11"):
    sys.path.insert(0, str(_ROOT / _dossier))

from abstraction_d5_p02 import Fait, Regle
from transfert_interdomaines_d5_p03 import CasCible
from ontologie_types_d5_p06 import OntologieTypes
from ancrage_relations_d5_p10 import (
    CorrespondancePredicat, ResultatP10, proposer_transfert_avec_ancrage_relations,
)
from proposition_relations_fr_d5_p11 import (
    DescriptionRelation, _similarite, _mots, _valider_description,
)


@dataclass(frozen=True)
class AncrageSensRelation:
    predicat: str
    domaine: str
    identifiant_sens: str
    roles: tuple[str, ...]
    polarite: str
    extrait_source: str
    localisateur_source: str
    identifiant_preuve: str = ""


@dataclass(frozen=True)
class ResultatP13:
    statut: str
    correspondances: tuple[CorrespondancePredicat, ...] = ()
    verification_p10: ResultatP10 | None = None
    raisons: tuple[str, ...] = ()


def _unique(items, predicat):
    return [x for x in items if x.predicat == predicat]


def proposer_transfert_par_sens_relationnel(
    regle: Regle,
    domaine_source: str,
    faits_source: Sequence[Fait],
    cas_cible: CasCible,
    ontologie: OntologieTypes,
    descriptions_source: Sequence[DescriptionRelation],
    descriptions_cible: Sequence[DescriptionRelation],
    ancrages_source: Sequence[AncrageSensRelation],
    ancrages_cible: Sequence[AncrageSensRelation],
    seuil_contextuel: float = 0.5,
) -> ResultatP13:
    """Aligne les prédicats par identifiant de sens, puis contrôle par P10."""
    contrats = []
    cibles_utilisees = set()

    for premisse in regle.premisses:
        ds = [d for d in descriptions_source
              if d.domaine == domaine_source and d.predicat == premisse.predicat]
        ass = [a for a in ancrages_source
               if a.domaine == domaine_source and a.predicat == premisse.predicat]
        if not ds or not ass:
            return ResultatP13("INDETERMINE", raisons=(
                "description_ou_ancrage_source_absent:" + premisse.predicat,))
        if len(ds) != 1 or len(ass) != 1:
            return ResultatP13("AMBIGUE", raisons=(
                "description_ou_ancrage_source_multiple:" + premisse.predicat,))
        d_source, a_source = ds[0], ass[0]
        erreur = _valider_description(d_source)
        if erreur:
            return ResultatP13("INDETERMINE", raisons=(erreur + ":" + premisse.predicat,))
        if (not a_source.identifiant_sens.strip() or not a_source.extrait_source.strip()
                or not a_source.localisateur_source.strip()):
            return ResultatP13("INDETERMINE", raisons=(
                "ancrage_sens_source_non_documente:" + premisse.predicat,))
        if a_source.roles != d_source.roles or a_source.polarite != d_source.polarite:
            return ResultatP13("REFUS", raisons=(
                "ancrage_sens_source_incoherent:" + premisse.predicat,))

        candidats = []
        conflits = []
        for d_cible in descriptions_cible:
            if d_cible.domaine != cas_cible.domaine:
                continue
            ac = [a for a in ancrages_cible
                  if a.domaine == cas_cible.domaine and a.predicat == d_cible.predicat]
            if len(ac) > 1:
                return ResultatP13("AMBIGUE", raisons=(
                    "ancrages_sens_cible_multiples:" + d_cible.predicat,))
            if not ac:
                continue
            a_cible = ac[0]
            erreur_cible = _valider_description(d_cible)
            if erreur_cible:
                continue
            if (not a_cible.identifiant_sens.strip() or not a_cible.extrait_source.strip()
                    or not a_cible.localisateur_source.strip()):
                continue
            if a_cible.roles != d_cible.roles or a_cible.polarite != d_cible.polarite:
                return ResultatP13("REFUS", raisons=(
                    "ancrage_sens_cible_incoherent:" + d_cible.predicat,))
            if a_cible.identifiant_sens != a_source.identifiant_sens:
                score, communs = _similarite(_mots(d_source.definition_fr),
                                             _mots(d_cible.definition_fr))
                if score >= 0.4 and communs >= 2:
                    conflits.append(d_cible.predicat)
                continue
            if set(d_source.roles) != set(d_cible.roles):
                continue
            permutation = tuple(d_cible.roles.index(role) for role in d_source.roles)
            candidats.append((d_cible, a_cible, permutation))

        if not candidats:
            if conflits:
                return ResultatP13("REFUS", raisons=(
                    "sens_relationnel_contradictoire_malgre_proximite_lexicale:"
                    + premisse.predicat + "->" + ",".join(sorted(conflits)),))
            return ResultatP13("INDETERMINE", raisons=(
                "aucun_ancrage_cible_du_meme_sens:" + premisse.predicat,))
        if len(candidats) > 1:
            return ResultatP13("AMBIGUE", raisons=(
                "plusieurs_predicats_cibles_portent_le_meme_sens:"
                + premisse.predicat,))
        d_cible, a_cible, permutation = candidats[0]
        if d_cible.predicat in cibles_utilisees:
            return ResultatP13("AMBIGUE", raisons=(
                "plusieurs_predicats_source_vers_un_predicat_cible:" + d_cible.predicat,))
        cibles_utilisees.add(d_cible.predicat)
        contrats.append(CorrespondancePredicat(
            predicat_source=d_source.predicat,
            predicat_cible=d_cible.predicat,
            permutation_arguments=permutation,
            justification=(
                "Correspondance par identifiant de sens commun "
                + a_source.identifiant_sens
                + "; identifiant déclaré, non appris"
            ),
            extrait_source=a_source.extrait_source,
            localisateur_source=a_source.localisateur_source,
            extrait_cible=a_cible.extrait_source,
            localisateur_cible=a_cible.localisateur_source,
        ))

    verification = proposer_transfert_avec_ancrage_relations(
        regle, domaine_source, faits_source, cas_cible, ontologie,
        tuple(contrats), seuil_contextuel,
    )
    return ResultatP13(
        verification.statut, tuple(contrats), verification,
        ("alignement_relationnel_par_identite_de_sens_declaree",
         "synonymie_lexicale_non_requise_si_sens_identique",
         "conflit_de_sens_bloque_meme_si_lexique_proche",
         "identifiants_de_sens_non_appris_et_non_authentifies",
         "validation_exterieure_requise"),
    )
