# -*- coding: utf-8 -*-
"""D5-P10 — ancrage explicite des correspondances de relations.

P09 propose des entités par voisinages typés. P10 exige en plus un contrat
explicite reliant chaque prédicat de prémisse source à un prédicat cible,
avec permutation des arguments et justification documentaire. Cela ne rend
pas le contrat vrai: cela vérifie sa cohérence avec les faits disponibles.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Sequence

_ROOT = Path(__file__).resolve().parents[1]
for _dossier in ("d5_p02", "d5_p03", "d5_p06", "d5_p07", "d5_p09"):
    sys.path.insert(0, str(_ROOT / _dossier))

from abstraction_d5_p02 import Fait, Regle
from transfert_interdomaines_d5_p03 import CasCible
from ontologie_types_d5_p06 import OntologieTypes
from alignement_contexte_d5_p09 import ResultatP09, proposer_transfert_contexte


@dataclass(frozen=True)
class CorrespondancePredicat:
    predicat_source: str
    predicat_cible: str
    permutation_arguments: tuple[int, ...]
    justification: str
    extrait_source: str
    localisateur_source: str
    extrait_cible: str = ""
    localisateur_cible: str = ""


@dataclass(frozen=True)
class ResultatP10:
    statut: str
    alignement: ResultatP09 | None = None
    correspondances_relations: tuple[CorrespondancePredicat, ...] = ()
    raisons: tuple[str, ...] = ()


def _verifier_contrat_relations(
    regle: Regle,
    liaison: dict[str, str],
    cas_cible: CasCible,
    contrats: Sequence[CorrespondancePredicat],
) -> tuple[str, tuple[str, ...]]:
    par_predicat = {}
    for contrat in contrats:
        if contrat.predicat_source in par_predicat:
            return "REFUS", ("correspondance_predicat_source_dupliquee:"
                             + contrat.predicat_source,)
        par_predicat[contrat.predicat_source] = contrat

    raisons = []
    for premisse in regle.premisses:
        contrat = par_predicat.get(premisse.predicat)
        if contrat is None:
            return "INDETERMINE", ("correspondance_predicat_absente:" + premisse.predicat,)
        arite = len(premisse.arguments)
        if (len(contrat.permutation_arguments) != arite
                or sorted(contrat.permutation_arguments) != list(range(arite))):
            return "REFUS", ("permutation_arguments_invalide:" + premisse.predicat,)
        if not contrat.predicat_cible.strip():
            return "REFUS", ("predicat_cible_vide:" + premisse.predicat,)
        if (not contrat.justification.strip() or not contrat.extrait_source.strip()
                or not contrat.localisateur_source.strip() or not contrat.extrait_cible.strip()
                or not contrat.localisateur_cible.strip()):
            return "INDETERMINE", ("preuve_semantique_incomplete:" + premisse.predicat,)

        attendus = [None] * arite
        for i, variable in enumerate(premisse.arguments):
            if variable not in liaison:
                return "INDETERMINE", ("variable_source_non_liee:" + variable,)
            attendus[contrat.permutation_arguments[i]] = liaison[variable]
        correspondance_trouvee = False
        for fait in cas_cible.faits:
            if (fait.domaine == cas_cible.domaine
                    and fait.atome.predicat == contrat.predicat_cible
                    and len(fait.atome.arguments) == arite
                    and tuple(fait.atome.arguments) == tuple(attendus)):
                correspondance_trouvee = True
                break
        if not correspondance_trouvee:
            return "INDETERMINE", (
                "relation_cible_non_observee_ou_arguments_non_conformes:"
                + premisse.predicat + "->" + contrat.predicat_cible,
            )
        raisons.append(
            "relation_ancree:" + premisse.predicat + "->" + contrat.predicat_cible
        )
    return "OK", tuple(raisons)


def proposer_transfert_avec_ancrage_relations(
    regle: Regle,
    domaine_source: str,
    faits_source: Sequence[Fait],
    cas_cible: CasCible,
    ontologie: OntologieTypes,
    contrats_relations: Sequence[CorrespondancePredicat],
    seuil_minimal: float = 0.5,
) -> ResultatP10:
    """Ne conserve un candidat P09 que si toutes les prémisses sont ancrées."""
    alignement = proposer_transfert_contexte(
        regle, domaine_source, faits_source, cas_cible, ontologie, seuil_minimal
    )
    if alignement.statut != "CANDIDAT_A_VERIFIER":
        return ResultatP10(
            alignement.statut, alignement, tuple(contrats_relations),
            ("alignement_contextuel_non_candidat:" + alignement.statut,),
        )
    liaison = {
        c.entite_source: c.entite_cible for c in alignement.correspondances
    }
    # P09 maps source entity -> target entity. Rebuild variable -> target entity
    # from the premise binding by using the source fact matched to each variable.
    from alignement_contexte_d5_p09 import _lier_premisses
    statut, solution = _lier_premisses(regle, faits_source, domaine_source, ontologie)
    if statut != "OK":
        return ResultatP10(statut, alignement, tuple(contrats_relations),
                           ("liaison_source_non_reproductible",))
    liaison_source, _ = solution
    liaison_cible = {}
    for variable, entite_source in liaison_source.items():
        if entite_source not in liaison:
            return ResultatP10("INDETERMINE", alignement, tuple(contrats_relations),
                               ("entite_source_sans_mapping:" + entite_source,))
        liaison_cible[variable] = liaison[entite_source]

    statut_contrat, raisons = _verifier_contrat_relations(
        regle, liaison_cible, cas_cible, contrats_relations
    )
    if statut_contrat != "OK":
        return ResultatP10(statut_contrat, alignement, tuple(contrats_relations), raisons)
    return ResultatP10(
        "CANDIDAT_A_VERIFIER", alignement, tuple(contrats_relations),
        raisons + (
            "ancrage_relationnel_verifie_sur_faits_cibles",
            "contrat_semantique_declare_par_un_operateur_non_appris",
            "justification_documentaire_non_authentifiee_par_ce_module",
            "validation_exterieure_requise",
        ),
    )
